"""
smartPark - Aplicación Principal (Headless)
Orquestador de video, Supabase y hardware.

Uso:
    python smartpark.py
"""

import cv2
import time
import threading
from datetime import datetime
from typing import Dict, Optional

from video_processor import VideoProcessor
from supabase_manager import SupabaseManager
from hardware_server import HardwareServer


# Coordenadas de cajones dentro del frame de la cámara A
# Ajusta estos valores según la posición real de tu maqueta
CAJON_COORDINATES = {
    "A-01": {"x": 50,  "y": 50,  "width": 100, "height": 100},
    "A-02": {"x": 160, "y": 50,  "width": 100, "height": 100},
    "B-01": {"x": 50,  "y": 170, "width": 100, "height": 100},
    "B-02": {"x": 160, "y": 170, "width": 100, "height": 100},
    "C-01": {"x": 270, "y": 50,  "width": 100, "height": 100},
    "C-02": {"x": 270, "y": 170, "width": 100, "height": 100},
}

# Intervalo entre actualizaciones a Supabase (segundos)
UPDATE_INTERVAL = 2


class SmartParkSystem:
    """Sistema principal de SmartPark"""

    def __init__(self):
        """Inicializa todos los módulos del sistema"""

        # --- Supabase ---
        self.db = SupabaseManager()
        print("[SISTEMA] Supabase conectado")

        # --- Procesador de video ---
        self.video_processor = VideoProcessor(
            threshold=30,
            min_pixels_occupied=100,
        )
        print("[SISTEMA] Procesador de video inicializado")

        # --- Servidor Flask para ESP32 ---
        self.hardware_server = HardwareServer(port=5000)
        self.hardware_server.register_vehicle_detected_handler(self.on_vehicle_detected)
        self.hardware_server.register_vehicle_left_handler(self.on_vehicle_left)
        self.hardware_server.register_barrier_request_handler(self.on_barrier_action)
        self.hardware_server.start()
        print("[SISTEMA] Servidor de hardware iniciado en puerto 5000")

        # --- Estado interno ---
        self.running = False
        self.camera_url_a: str = ""
        self.camera_url_b: str = ""
        self.video_threads = []

        # Estado de barrera (para evitar doble apertura)
        self._barrier_lock = threading.Lock()
        self.barrier_open = False

    # ------------------------------------------------------------------
    # Inicialización
    # ------------------------------------------------------------------

    def inicializar_desde_bd(self) -> bool:
        """Lee la configuración de cámaras y cajones desde Supabase"""
        print("\n[INIT] Leyendo configuración desde Supabase...")

        self.camera_url_a = self.db.get_configuracion("ENDPOINT_CAM_A")
        self.camera_url_b = self.db.get_configuracion("ENDPOINT_CAM_B")

        if not self.camera_url_a:
            print("[ERROR] ENDPOINT_CAM_A no encontrado en configuracion_sistema")
            return False
        if not self.camera_url_b:
            print("[ERROR] ENDPOINT_CAM_B no encontrado en configuracion_sistema")
            return False

        print(f"[INIT] Cámara A: {self.camera_url_a}")
        print(f"[INIT] Cámara B: {self.camera_url_b}")

        # Registrar ROIs para los cajones que existen en la BD
        cajones = self.db.get_all_cajones()
        if not cajones:
            print("[ERROR] No se encontraron cajones en BD")
            return False

        print(f"[INIT] {len(cajones)} cajones encontrados:")
        for cajon in cajones:
            codigo = cajon.get("codigo")
            if codigo in CAJON_COORDINATES:
                coords = CAJON_COORDINATES[codigo]
                self.video_processor.add_roi(
                    codigo=codigo,
                    x=coords["x"],
                    y=coords["y"],
                    width=coords["width"],
                    height=coords["height"],
                )
                print(f"  ✓ {codigo} (Piso {cajon.get('piso')}, Zona {cajon.get('zona')})")
            else:
                print(f"  ⚠ {codigo} sin coordenadas de ROI definidas")

        return True

    def capturar_imagen_base(self) -> bool:
        """Captura el primer frame de la cámara A como imagen de referencia"""
        print("[INIT] Capturando imagen base desde Cámara A...")
        try:
            self.video_processor.capture_base_frame_from_stream(self.camera_url_a)
            print("[INIT] ✓ Imagen base capturada")
            return True
        except Exception as e:
            print(f"[ERROR] No se pudo capturar imagen base: {e}")
            return False

    # ------------------------------------------------------------------
    # Loop de cámara
    # ------------------------------------------------------------------

    def procesar_stream_camera(self, camera_url: str, camera_name: str):
        """
        Hilo que procesa el stream MJPEG de una cámara.
        Detecta ocupación cada UPDATE_INTERVAL segundos y actualiza Supabase
        únicamente cuando hay un cambio de estado.
        """
        print(f"[CAMERA {camera_name}] Conectando a {camera_url}...")

        cap = cv2.VideoCapture(camera_url)
        if not cap.isOpened():
            print(f"[ERROR {camera_name}] No se pudo abrir stream")
            return

        print(f"[CAMERA {camera_name}] ✓ Conectado")

        last_update_time = 0.0
        # Copia del estado anterior para detectar cambios
        estado_anterior: Dict[str, Optional[bool]] = {}

        while self.running:
            ret, frame = cap.read()
            if not ret:
                print(f"[WARN {camera_name}] Error leyendo frame, reintentando...")
                time.sleep(1)
                continue

            current_time = time.time()
            if current_time - last_update_time < UPDATE_INTERVAL:
                continue

            try:
                occupancy = self.video_processor.detect_occupancy(frame)
                last_update_time = current_time

                cambios = []
                for codigo, ocupado in occupancy.items():
                    anterior = estado_anterior.get(codigo)
                    if anterior != ocupado:
                        # Hay cambio real → actualizar Supabase
                        if self.db.actualizar_estado_cajon(codigo, ocupado):
                            estado_anterior[codigo] = ocupado
                            cambios.append(
                                f"{codigo}={'OCP' if ocupado else 'LIB'}"
                            )

                if cambios:
                    ts = datetime.now().strftime("%H:%M:%S")
                    print(f"[{camera_name} {ts}] Cambios: {', '.join(cambios)}")

            except Exception as e:
                print(f"[ERROR {camera_name}] Procesando frame: {e}")

        cap.release()
        print(f"[CAMERA {camera_name}] Stream cerrado")

    # ------------------------------------------------------------------
    # Callbacks de hardware (ESP32 → Flask → aquí)
    # ------------------------------------------------------------------

    def on_vehicle_detected(self, data: Dict):
        """
        Se llama cuando el sensor IR detecta un vehículo en la entrada.
        Abre la barrera automáticamente si hay espacio disponible.
        """
        print("[SENSOR] ⚠️  VEHÍCULO DETECTADO EN ENTRADA")

        espacio_disponible = self.db.get_espacio_disponible()
        print(f"[SENSOR] Espacios disponibles: {espacio_disponible}")

        with self._barrier_lock:
            if self.barrier_open:
                print("[BARRERA] Ya está abierta, ignorando solicitud")
                return

            if espacio_disponible > 0:
                if self.db.abrir_barrera_entrada():
                    self.barrier_open = True
                    print("[BARRERA] ✓ Entrada abierta")
            else:
                print("[BARRERA] ✗ No hay espacio disponible — barrera permanece cerrada")

    def on_vehicle_left(self, data: Dict):
        """
        Se llama cuando el sensor detecta que el vehículo pasó la barrera.
        Cierra la barrera de entrada.
        """
        print(f"[SENSOR] Vehículo pasó barrera: {data}")

        with self._barrier_lock:
            if not self.barrier_open:
                return
            if self.db.cerrar_barrera_entrada():
                self.barrier_open = False
                print("[BARRERA] ✓ Entrada cerrada")

    def on_barrier_action(self, data: Dict):
        """
        Control manual de barrera desde el panel de Yii2 o petición HTTP directa.
        Espera: {'action': 'open'|'close', 'data': {...}}
        """
        accion = data.get("action")
        print(f"[CONTROL] Acción manual de barrera: {accion}")

        with self._barrier_lock:
            if accion == "open":
                if self.db.abrir_barrera_entrada():
                    self.barrier_open = True
            elif accion == "close":
                if self.db.cerrar_barrera_entrada():
                    self.barrier_open = False
            else:
                print(f"[WARN] Acción desconocida: {accion}")

    # ------------------------------------------------------------------
    # Ciclo de vida
    # ------------------------------------------------------------------

    def iniciar(self):
        """Inicia el sistema completo"""
        print("\n" + "=" * 60)
        print("  SMARTPARK - Sistema de Detección de Espacios")
        print("=" * 60 + "\n")

        # 1. Configuración desde Supabase
        if not self.inicializar_desde_bd():
            print("[ERROR] Fallo en inicialización. Abortando.")
            return

        # 2. Imagen base
        if not self.capturar_imagen_base():
            print("[ERROR] No se pudo capturar imagen base. Abortando.")
            return

        # 3. Lanzar hilo de cámara A
        self.running = True

        thread_cam_a = threading.Thread(
            target=self.procesar_stream_camera,
            args=(self.camera_url_a, "CAM-A"),
            daemon=True,
            name="Thread-CamA",
        )
        thread_cam_a.start()
        self.video_threads.append(thread_cam_a)

        # 4. Lanzar hilo de cámara B (sin ROIs aún, solo muestra el stream)
        thread_cam_b = threading.Thread(
            target=self.procesar_stream_camera,
            args=(self.camera_url_b, "CAM-B"),
            daemon=True,
            name="Thread-CamB",
        )
        thread_cam_b.start()
        self.video_threads.append(thread_cam_b)

        print("\n[SISTEMA] ✓ SmartPark corriendo. Presiona Ctrl+C para detener.\n")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n[SISTEMA] Interrupción recibida")
            self.detener()

    def detener(self):
        """Detiene el sistema y cierra barreras"""
        print("[SISTEMA] Deteniendo...")
        self.running = False

        # Cerrar ambas barreras por seguridad
        self.db.cerrar_barrera_entrada()
        self.db.cerrar_barrera_salida()

        for thread in self.video_threads:
            thread.join(timeout=5)

        print("[SISTEMA] ✓ SmartPark detenido correctamente")


if __name__ == "__main__":
    system = SmartParkSystem()
    system.iniciar()
