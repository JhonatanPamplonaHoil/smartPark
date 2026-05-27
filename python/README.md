# smartPark - Sistema Inteligente de Detección de Espacios

Versión Python de smartPark que detecta la ocupación de cajones de estacionamiento en tiempo real mediante cámaras IP, procesa video con OpenCV, y sincroniza con Supabase.

## 🏗️ Arquitectura

```
ESP32-CAM (Cámaras MJPEG)
    ↓
Python (OpenCV + Background Subtraction)
    ↓
├─ Supabase (BD + RPC calls)
├─ Flask Server (Control Hardware)
└─ Yii2 / React Native (Visualización)
```

### Componentes Principales

1. **video_processor.py** - Detección de ocupación con Background Subtraction
2. **supabase_manager.py** - Integración con Supabase
3. **hardware_server.py** - Flask server para comunicación ESP32
4. **smartpark.py** - Orquestador principal

## 📋 Requisitos

- Python 3.8+
- OpenCV
- Supabase-py
- Flask
- PySerial
- NumPy
- python-dotenv

## 🚀 Instalación Rápida

### 1. Clonar y navegar

```bash
cd c:\Users\crist\source\repos\smartPark\smartPark\python
```

### 2. Crear entorno virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar Supabase

Copiar y editar `.env`:

```bash
cp .env.example .env
```

Luego editar `.env` con tus credenciales de Supabase:

```env
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_KEY=tu-anon-key
ENDPOINT_CAM_A=http://192.168.1.10/feed
ENDPOINT_CAM_B=http://192.168.1.11/feed
```

### 5. Inicializar el sistema

```bash
python init_system.py
```

### 6. Pruebas

```bash
python test_system.py
```

### 7. Ejecutar

```bash
python smartpark.py
```

## ⚙️ Configuración

## ⚙️ Configuración

### Variables de Entorno (.env)

Archivo `.env` (copiar de `.env.example`):

```env
# Supabase PostgreSQL
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_KEY=tu-anon-key

# Endpoints de Cámaras (desde seeds.sql)
ENDPOINT_CAM_A=http://192.168.1.10/feed
ENDPOINT_CAM_B=http://192.168.1.11/feed

# Servidor Local
HARDWARE_SERVER_HOST=0.0.0.0
HARDWARE_SERVER_PORT=5000

# Detección
VIDEO_THRESHOLD=30           # 0-255: Aumentar = menos sensible
MIN_PIXELS_OCCUPIED=100      # Mínimo píxeles para marcar ocupado
UPDATE_INTERVAL_SECONDS=2    # Frecuencia de actualización
```

### Mapeo de Cajones (ROIs)

En `smartpark.py`, función `inicializar_desde_bd()`:

```python
cajon_coordinates = {
    "A-01": {"x": 50, "y": 50, "width": 100, "height": 100, "zona": "A"},
### Inicialización (primera vez)

```bash
python init_system.py
```

Esto crea:
- Carpetas necesarias (`logs/`, `data/`, `calibration/`)
- Valida configuración de `.env`
- Verifica todas las dependencias

### Pruebas

```bash
python test_system.py
```

Valida:
- ✓ Conexión a Supabase
- ✓ Acceso a cámaras
- ✓ Configuración del sistema

### Ejecución Normal

```bash
python smartpark.py
```

### Salida Esperada

```
============================================================
SMARTPARK - Sistema de Detección de Espacios
============================================================

[DB] Conectado a Supabase
[SISTEMA] Procesador de video inicializado
[SISTEMA] Servidor de hardware iniciado

[INIT] Leyendo configuración desde Supabase...
[INIT] Cámara A: http://192.168.1.10/feed
[INIT] Cámara B: http://192.168.1.11/feed
[INIT] Se encontraron 6 cajones:
  - A-01 (Piso 1, Zona A)
  - A-02 (Piso 2, Zona A)
  - B-01 (Piso 1, Zona B)
  - B-02 (Piso 2, Zona B)
  - C-01 (Piso 1, Zona C)
  - C-02 (Piso 2, Zona C)

[INIT] Capturando imágenes base...
[INIT] Imagen base capturada desde Cámara A

[CAMERA CAM-A] Conectando a http://192.168.1.10/feed...
[CAMERA CAM-A] ✓ Conectado

[CAMERA CAM-B] Conectando a http://192.168.1.11/feed...
[CAMERA CAM-B] ✓ Conectado

[SISTEMA] SmartPark iniciado exitosamente
[SISTEMA] Presiona Ctrl+C para detener

[CAM-A - 12:34:56] A-01=LIB, A-02=LIB, B-01=LIB, B-02=LIB
[CAM-A - 12:34:58] A-01=OCP, A-02=LIB, B-01=LIB, B-02=LIB
[DB] Cajón A-01: OCUPADO

### Salida esperada

```
============================================================
SMARTPARK - Sistema de Detección de Espacios
============================================================

[SISTEMA] Supabase conectado
[SISTEMA] Procesador de video inicializado
[SISTEMA] Servidor de hardware iniciado
[INIT] Leyendo configuración desde Supabase...
[INIT] Cámara A: http://192.168.1.100/stream
[INIT] Cámara B: http://192.168.1.101/stream
[INIT] Se encontraron 4 cajones
[INIT] Capturando imágenes base...
[INIT] Imagen base capturada desde Cámara A
[CAMERA CAM-A] Conectando...
[CAMERA CAM-A] Conectado
[CAMERA CAM-B] Conectando...
[CAMERA CAM-B] Conectado

[SISTEMA] SmartPark iniciado exitosamente
[SISTEMA] Presiona Ctrl+C para detener

[CAM-A - 12:34:56] {'A-01': False, 'A-02': False, 'B-01': False, 'B-02': False}
```

## 🔌 Comunicación con Hardware

### Endpoint: Vehículo Detectado

```bash
POST http://localhost:5000/sensor/vehicle-detected
Content-Type: application/json

{
  "sensor_id": "sensor_entrada",
  "timestamp": "2024-05-27T12:34:56Z"
}
```

### Endpoint: Control de Barrera

```bash
POST http://localhost:5000/control/barrier/open
Content-Type: application/json

{
  "barrier_id": "entrada",
  "action": "open"
}
```

## 🎥 Algoritmo de Detección

### Background Subtraction

1. **Captura imagen base** al iniciar (estacionamiento vacío)
2. **Convierte a escala de grises** y aplica Gaussian Blur
3. **Cada frame:**
   - Calcula diferencia absoluta con imagen base
   - Aplica umbral (threshold)
   - Operaciones morfológicas (dilate/erode)
   - Cuenta píxeles blancos en cada ROI
4. **Si supera mínimo** → marca como ocupado
5. **Actualiza Supabase** automáticamente

### Por qué Background Subtraction

- ✅ Rápido y ligero (sin IA)
- ✅ Ideal para maqueta controlada
- ✅ Baja latencia
- ✅ Funciona sin internet (solo red local)
- ❌ Requiere cámara estática y buena iluminación

## 📊 Flujo de Datos

```
1. ESP32-CAM
   └─→ Streaming MJPEG (HTTP)

2. Python (video_processor.py)
   └─→ OpenCV + Background Subtraction
       └─→ Detecta ocupación

3. Supabase (supabase_manager.py)
   └─→ UPDATE cajon (tabla)
   └─→ Dispara triggers automáticamente
       └─→ CREATE visita (table)
       └─→ RPC fn_cambiar_estado_barrera

4. Aplicaciones
   └─→ Yii2 (Panel Admin)
   └─→ React Native (App Móvil)
   └─→ WebSockets (Tiempo Real)
```

## 🛠️ Personalización

### Ajustar Sensibilidad

En `video_processor.py`:

```python
VideoProcessor(
    threshold=30,              # 0-255, aumentar = menos sensible
    min_pixels_occupied=100    # Mínimo píxeles para ocupado
)
```

### Agregar más Cajones

En `smartpark.py`:

```python
cajon_coordinates = {
    "A-01": {"x": 50, "y": 50, "width": 100, "height": 100},
    "A-02": {"x": 160, "y": 50, "width": 100, "height": 100},
    "A-03": {"x": 270, "y": 50, "width": 100, "height": 100},
    # ... más cajones
}
```

## 🐛 Troubleshooting★ Aplicación principal (EJECUTAR ESTO)
├── video_processor.py        # Detección con OpenCV + Background Subtraction
├── supabase_manager.py       # Cliente de Supabase PostgreSQL
├── hardware_server.py        # Servidor Flask (ESP32 ↔ Python)
│
├── init_system.py            # Inicialización (primera vez)
├── test_system.py            # Pruebas de conexión
├── check_setup.py            # Validar dependencias
│
├── requirements.txt          # Dependencias Python
├── .env                      # Variables de entorno (CONFIDENCIAL)
├── .env.example              # Template de .env
├── .gitignore                # Ignorar archivos en Git
### Cámaras ESP32-CAM

1. **Fijación Absoluta:** Los ESP32-CAM DEBEN estar completamente fijos. Cualquier movimiento causa falsos positivos.

2. **Iluminación Constante:** Mantén la iluminación lo más constante posible. Cambios de luz causan cambios detectados en el fondo.

3. **RED LOCAL:** El sistema funciona en la red local (192.168.x.x). Las cámaras streaming via MJPEG local.

4. **INTERNET (Supabase):** Se usa para sincronizar con la BD. Si falla, la maqueta sigue funcionando (sin sincronizar).

### Background Subtraction

Este sistema usa **sustracción de fondo (MOG2)** en lugar de modelos de IA:

- ✅ **Rápido:** ~30fps sin GPU
- ✅ **Ligero:** <50MB RAM
- ✅ **Confiable:** Para entornos controlados
- ✅ **Offline:** Funciona sin internet
- ❌ **Requiere:** Cámara fija + iluminación estable

### Triggers y RPC

Los cambios de estado se sincronizan automáticamente:

1. Python detecta ocupación
2. Python actualiza `cajon.estado_id`
3. PostgreSQL dispara triggers:
   - `trg_cajon_ocupado` → crea `visita` activa
   - `trg_cajon_libre` → completa `visita`
4. Supabase emite WebSockets
5. Yii2 + React Native se actualizan automáticamente

### Arquitectura de Estrella Centralizada

```
ESP32-CAM          ESP32 Sensores
    ↓                    ↓
    └→ Python (Este PC) ←┘
       ├─→ OpenCV (Detección)
       ├─→ Supabase (BD)
       └─→ Flask (HTTP Local)
           └─→ Yii2 / React Native
```

### "Módulo PyQt5 no encontrado"

```bash
# Si usas la interfaz gráfica, instala:
pip install PyQt5
```

### "ModuleNotFoundError: No module named 'cv2'"

```bash
pip install opencv-python
```

### Falsos positivos (cajón detectado como ocupado sin carrito)

- Recalibra con una nueva imagen base
- Aumenta el `threshold`
- Mejora la iluminación
- Verifica que la cámara esté completamente fija

## 📁 Estructura del Proyecto

```
python/
├── smartpark.py              # Aplicación principal
├── video_processor.py        # Detección OpenCV
├── supabase_manager.py       # Integración BD
├── hardware_server.py        # Servidor Flask
├── check_setup.py            # Validar instalación
├── requirements.txt          # Dependencias
├── .env.example              # Variables de entorno
├── README.md                 # Este archivo
└── venv/                     # Entorno virtual
```

## 🚨 Notas Importantes

1. **Cámara Estática:** Los ESP32-CAM deben estar COMPLETAMENTE fijos. Cualquier movimiento causa falsos positivos.

2. **Iluminación:** Mantén la iluminación lo más constante posible. Cambios de luz causan cambios en el fondo.

3. **Red Local:** El sistema funciona en la red local. Para Supabase, necesita conexión a internet (pero puede fallar sin perder control de la maqueta).

4. **Sincronización:** Supabase usa WebSockets, así que los cambios se ven en tiempo real en Yii2 y React Native.

5. **RPC Calls:** Los triggers en PostgreSQL crean automáticamente los registros de visitas. Python solo actualiza el estado del cajón.

## 📝 Ejemplo de Uso Completo

```python
from smartpark import SmartParkSystem

# Crear sistema
system = SmartParkSystem()

# Iniciar
system.iniciar()
```

O ejecutar directamente:

```bash
python smartpark.py
```

## 🔗 Documentación Relacionada

- [Supabase Python Client](https://github.com/supabase-community/supabase-py)
- [OpenCV Docs](https://docs.opencv.org/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [ESP32 Getting Started](https://docs.espressif.com/projects/esp-idf/en/latest/)

## 👥 Equipo

- Backend: Yii2
- Frontend: React Native
- Visión: Python + OpenCV
- Hardware: ESP32 + ESP32-CAM
- BD: Supabase (PostgreSQL)

## 📄 Licencia

MIT License

