"""
smartPark - GUI de Monitoreo (PyQt5)
Muestra el feed de las ESP32-CAM, detecta ocupación y sincroniza con Supabase.
"""

import sys
import os
import time
import threading
from io import BytesIO
from datetime import datetime

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QComboBox, QTextEdit, QListWidget, QListWidgetItem,
)
from PyQt5.QtGui import QPixmap, QImage, QFont, QColor
from PyQt5.QtCore import Qt, QThread, pyqtSignal

from PIL import Image, ImageDraw, ImageFont as PILFont
import numpy as np

from camera_worker import CameraWorker
from image_processor import ImageProcessor
from supabase_manager import SupabaseManager

import serial
from serial.tools import list_ports


# Mapa cajón → índice de cámara y ROI (ajustar a tu maqueta)
# Cámara 1 cubre cajones A-01 y A-02
# Cámara 2 queda disponible para ampliar
CAM1_ROIS = {
    "A-01": (25,  40, 135, 200),   # (x, y, x2, y2) en píxeles QVGA
    "A-02": (165, 40, 275, 195),
}


class SmartParkApp(QMainWindow):
    # Señal para actualizar la GUI desde hilos secundarios
    _log_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("smartPark - Sistema de Detección de Espacios")
        self.setGeometry(100, 100, 1050, 720)

        # --- Estado ---
        self.serial_port1 = None
        self.serial_port2 = None
        self.base_image1: Image.Image | None = None
        self.base_image2: Image.Image | None = None
        self.camera_worker1: CameraWorker | None = None
        self.camera_worker2: CameraWorker | None = None

        # Estado de ocupación detectado por cámara
        self.cam1_states: dict[str, bool] = {k: False for k in CAM1_ROIS}

        # Procesador de imagen (PIL + numpy)
        self.image_processor = ImageProcessor()

        # Conexión a Supabase (opcional — se intenta al arrancar)
        self.db: SupabaseManager | None = None
        self._init_supabase()

        # Conectar señal de log al hilo principal
        self._log_signal.connect(self._append_log)

        self.init_ui()

    # ------------------------------------------------------------------
    # Supabase
    # ------------------------------------------------------------------

    def _init_supabase(self):
        """Intenta conectarse a Supabase. La app sigue funcionando sin conexión."""
        try:
            self.db = SupabaseManager()
        except Exception as e:
            print(f"[WARN] Supabase no disponible: {e}")
            self.db = None

    def _sync_cajon_supabase(self, codigo: str, ocupado: bool):
        """Actualiza un cajón en Supabase en un hilo aparte para no bloquear la GUI"""
        if self.db is None:
            return
        threading.Thread(
            target=self.db.actualizar_estado_cajon,
            args=(codigo, ocupado),
            daemon=True,
        ).start()

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout()

        # ---- Fila de puerto COM ----
        port_layout = QHBoxLayout()
        port_layout.addWidget(QLabel("Puerto COM:"))
        self.port_combo = QComboBox()
        port_layout.addWidget(self.port_combo)
        btn_refresh = QPushButton("Actualizar Puertos")
        btn_refresh.clicked.connect(self.load_ports)
        port_layout.addWidget(btn_refresh)

        # Indicador de Supabase
        self.supabase_label = QLabel()
        self._update_supabase_indicator()
        port_layout.addStretch()
        port_layout.addWidget(QLabel("Supabase:"))
        port_layout.addWidget(self.supabase_label)

        main_layout.addLayout(port_layout)

        # ---- Dos cámaras ----
        cameras_layout = QHBoxLayout()
        cameras_layout.addLayout(self._build_camera_panel(1))
        cameras_layout.addLayout(self._build_camera_panel(2))
        main_layout.addLayout(cameras_layout)

        # ---- Log ----
        main_layout.addWidget(QLabel("Registro de acciones:"))
        self.action_list = QListWidget()
        main_layout.addWidget(self.action_list)

        main_widget.setLayout(main_layout)
        self.load_ports()
        self.log_action("Aplicación iniciada. Selecciona un puerto COM y conecta la cámara.")

    def _build_camera_panel(self, cam_id: int) -> QVBoxLayout:
        """Construye el panel visual de una cámara"""
        layout = QVBoxLayout()

        title = QLabel(f"Cámara {cam_id}")
        title.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(title)

        img_label = QLabel()
        img_label.setStyleSheet("border: 2px solid #555;")
        img_label.setMinimumSize(320, 240)
        img_label.setAlignment(Qt.AlignCenter)
        img_label.mouseDoubleClickEvent = (
            lambda e, c=cam_id: self.calibrate_camera(c)
        )

        status = QTextEdit()
        status.setReadOnly(True)
        status.setMaximumHeight(28)
        status.setText("Desconectado")
        status.setStyleSheet("background-color: #d3d3d3; border:none;")

        btn_connect = QPushButton("Conectar")
        btn_disconnect = QPushButton("Desconectar")
        btn_connect.clicked.connect(lambda: self.connect_camera(cam_id))
        btn_disconnect.clicked.connect(lambda: self.disconnect_camera(cam_id))

        btn_row = QHBoxLayout()
        btn_row.addWidget(btn_connect)
        btn_row.addWidget(btn_disconnect)

        layout.addWidget(img_label)
        layout.addWidget(status)
        layout.addLayout(btn_row)

        # Guardar referencias por ID de cámara
        setattr(self, f"image_label{cam_id}", img_label)
        setattr(self, f"status_text{cam_id}", status)

        return layout

    def _update_supabase_indicator(self):
        if self.db:
            self.supabase_label.setText("🟢 Conectado")
            self.supabase_label.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.supabase_label.setText("🔴 Sin conexión")
            self.supabase_label.setStyleSheet("color: red; font-weight: bold;")

    # ------------------------------------------------------------------
    # Puertos COM
    # ------------------------------------------------------------------

    def load_ports(self):
        self.port_combo.clear()
        ports = [p.device for p in list_ports.comports()]
        self.port_combo.addItems(ports if ports else ["No hay puertos disponibles"])
        self.log_action(f"Puertos actualizados: {len(ports)} disponibles")

    # ------------------------------------------------------------------
    # Conexión de cámaras
    # ------------------------------------------------------------------

    def connect_camera(self, cam_id: int):
        port_text = self.port_combo.currentText()
        if port_text == "No hay puertos disponibles":
            self.log_action("Error: No hay puertos COM disponibles")
            return

        status: QTextEdit = getattr(self, f"status_text{cam_id}")

        try:
            # Cerrar si ya había una conexión abierta
            self.disconnect_camera(cam_id, silent=True)

            sp = serial.Serial(port_text, 115200, timeout=1)
            sp.reset_input_buffer()
            setattr(self, f"serial_port{cam_id}", sp)

            worker = CameraWorker(
                sp,
                frame_callback=(
                    self.process_frame1 if cam_id == 1 else self.process_frame2
                ),
            )
            worker.start()
            setattr(self, f"camera_worker{cam_id}", worker)

            status.setText("Conectado")
            status.setStyleSheet("background-color: #90EE90; border:none;")
            self.log_action(
                f"Cámara {cam_id} conectada en {port_text}. "
                "Espera a que aclare y da doble clic para calibrar."
            )
        except Exception as e:
            status.setText("Error")
            status.setStyleSheet("background-color: #FFB6C6; border:none;")
            self.log_action(f"Error al conectar cámara {cam_id}: {e}")

    def disconnect_camera(self, cam_id: int, silent: bool = False):
        worker: CameraWorker | None = getattr(self, f"camera_worker{cam_id}", None)
        sp = getattr(self, f"serial_port{cam_id}", None)
        status: QTextEdit = getattr(self, f"status_text{cam_id}")
        img_label: QLabel = getattr(self, f"image_label{cam_id}")

        try:
            if worker:
                worker.stop()
                worker.wait()
                setattr(self, f"camera_worker{cam_id}", None)

            if sp and sp.is_open:
                sp.close()
                setattr(self, f"serial_port{cam_id}", None)

            if cam_id == 1:
                self.base_image1 = None
            else:
                self.base_image2 = None

            img_label.clear()

            if not silent:
                status.setText("Desconectado")
                status.setStyleSheet("background-color: #d3d3d3; border:none;")
                self.log_action(f"Cámara {cam_id} desconectada.")

        except Exception as e:
            if not silent:
                self.log_action(f"Error desconectando cámara {cam_id}: {e}")

    def calibrate_camera(self, cam_id: int):
        if cam_id == 1:
            self.base_image1 = None
        else:
            self.base_image2 = None
        self.log_action(f"Cámara {cam_id} recalibrando — se capturará nueva imagen base.")

    # ------------------------------------------------------------------
    # Procesamiento de frames
    # ------------------------------------------------------------------

    def process_frame1(self, frame_bytes: bytes):
        """Procesa frames de la cámara 1: detecta ocupación y sincroniza Supabase"""
        try:
            image = Image.open(BytesIO(frame_bytes))

            # Primer frame → imagen base
            if self.base_image1 is None:
                self.base_image1 = image.copy()
                self.log_action("✓ Imagen base cámara 1 capturada. Calibración lista.")
                return

            draw_image = image.copy()
            draw = ImageDraw.Draw(draw_image)
            font = PILFont.load_default()

            for codigo, rect in CAM1_ROIS.items():
                ocupado = self.image_processor.check_space_occupied(
                    image, self.base_image1, rect
                )

                # Detectar cambio de estado → sincronizar Supabase
                if ocupado != self.cam1_states.get(codigo):
                    self.cam1_states[codigo] = ocupado
                    self._sync_cajon_supabase(codigo, ocupado)
                    estado = "OCUPADO" if ocupado else "LIBRE"
                    self._log_signal.emit(f"[CAM1] {codigo} → {estado}")

                # Dibujar ROI
                color = (255, 0, 0) if ocupado else (0, 200, 0)
                label = "OCUPADO" if ocupado else "LIBRE"
                draw.rectangle(rect, outline=color, width=3)
                draw.text((rect[0], rect[1] - 14), f"{codigo}: {label}", fill=color, font=font)

            self._display_image(draw_image, self.image_label1)

        except Exception as e:
            self.log_action(f"Error procesando frame cámara 1: {e}")

    def process_frame2(self, frame_bytes: bytes):
        """Procesa frames de la cámara 2 (visualización sin ROIs por ahora)"""
        try:
            image = Image.open(BytesIO(frame_bytes))

            if self.base_image2 is None:
                self.base_image2 = image.copy()
                self.log_action("✓ Imagen base cámara 2 capturada.")
                return

            self._display_image(image, self.image_label2)

        except Exception as e:
            self.log_action(f"Error procesando frame cámara 2: {e}")

    # ------------------------------------------------------------------
    # Helpers de display
    # ------------------------------------------------------------------

    def _display_image(self, pil_image: Image.Image, label: QLabel):
        """Convierte imagen PIL a QPixmap y la muestra en el label"""
        rgb = pil_image.convert("RGB")
        data = rgb.tobytes("raw", "RGB")
        q_image = QImage(data, rgb.width, rgb.height, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(q_image).scaled(
            320, 240, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        label.setPixmap(pixmap)

    # ------------------------------------------------------------------
    # Log
    # ------------------------------------------------------------------

    def log_action(self, message: str):
        """Registra un mensaje en la lista de acciones (hilo principal)"""
        self._append_log(message)

    def _append_log(self, message: str):
        ts = datetime.now().strftime("%H:%M:%S")
        item = QListWidgetItem(f"[{ts}] {message}")
        self.action_list.addItem(item)
        self.action_list.scrollToItem(item)

    # ------------------------------------------------------------------
    # Cierre
    # ------------------------------------------------------------------

    def closeEvent(self, event):
        self.disconnect_camera(1, silent=True)
        self.disconnect_camera(2, silent=True)
        event.accept()


def main():
    app = QApplication(sys.argv)
    window = SmartParkApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
