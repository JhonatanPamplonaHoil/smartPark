"""
smartPark - Servidor Flask para comunicación con ESP32
Recibe peticiones del sensor IR y controla barrera/LEDs
"""

from flask import Flask, request, jsonify
import threading
from typing import Callable, Optional

app = Flask(__name__)


class HardwareServer:
    """Servidor para comunicación con hardware ESP32"""
    
    def __init__(self, port: int = 5000, host: str = "0.0.0.0"):
        self.port = port
        self.host = host
        self.app = Flask(__name__)
        
        # Callbacks
        self.on_vehicle_detected: Optional[Callable] = None
        self.on_vehicle_left: Optional[Callable] = None
        self.on_barrier_request: Optional[Callable] = None
        
        self._setup_routes()
    
    def _setup_routes(self):
        """Configura las rutas del servidor"""
        
        @self.app.route('/health', methods=['GET'])
        def health():
            return jsonify({'status': 'ok'}), 200
        
        @self.app.route('/sensor/vehicle-detected', methods=['POST'])
        def vehicle_detected():
            """Recibe notificación del sensor IR cuando detecta vehículo"""
            try:
                data = request.get_json()
                
                if self.on_vehicle_detected:
                    self.on_vehicle_detected(data)
                
                return jsonify({'status': 'ok', 'message': 'Vehículo detectado'}), 200
            except Exception as e:
                return jsonify({'status': 'error', 'message': str(e)}), 500
        
        @self.app.route('/sensor/vehicle-left', methods=['POST'])
        def vehicle_left():
            """Recibe notificación cuando un vehículo abandona la zona"""
            try:
                data = request.get_json()
                
                if self.on_vehicle_left:
                    self.on_vehicle_left(data)
                
                return jsonify({'status': 'ok', 'message': 'Vehículo salió'}), 200
            except Exception as e:
                return jsonify({'status': 'error', 'message': str(e)}), 500
        
        @self.app.route('/control/barrier/open', methods=['POST'])
        def open_barrier():
            """Abre la barrera"""
            try:
                data = request.get_json()
                
                if self.on_barrier_request:
                    self.on_barrier_request({'action': 'open', 'data': data})
                
                return jsonify({'status': 'ok', 'message': 'Barrera abierta'}), 200
            except Exception as e:
                return jsonify({'status': 'error', 'message': str(e)}), 500
        
        @self.app.route('/control/barrier/close', methods=['POST'])
        def close_barrier():
            """Cierra la barrera"""
            try:
                data = request.get_json()
                
                if self.on_barrier_request:
                    self.on_barrier_request({'action': 'close', 'data': data})
                
                return jsonify({'status': 'ok', 'message': 'Barrera cerrada'}), 200
            except Exception as e:
                return jsonify({'status': 'error', 'message': str(e)}), 500
        
        @self.app.route('/control/led', methods=['POST'])
        def control_led():
            """Controla los LEDs (rojo/verde)"""
            try:
                data = request.get_json()
                color = data.get('color')  # 'red' o 'green'
                
                # Aquí iría la lógica para controlar los LEDs
                return jsonify({'status': 'ok', 'message': f'LED {color} activado'}), 200
            except Exception as e:
                return jsonify({'status': 'error', 'message': str(e)}), 500
    
    def start(self):
        """Inicia el servidor en un thread separado"""
        thread = threading.Thread(
            target=self.app.run,
            kwargs={'host': self.host, 'port': self.port, 'debug': False}
        )
        thread.daemon = True
        thread.start()
        print(f"[HARDWARE SERVER] Iniciado en {self.host}:{self.port}")
    
    def register_vehicle_detected_handler(self, callback: Callable):
        """Registra un handler para cuando se detecta un vehículo"""
        self.on_vehicle_detected = callback
    
    def register_vehicle_left_handler(self, callback: Callable):
        """Registra un handler para cuando se va un vehículo"""
        self.on_vehicle_left = callback
    
    def register_barrier_request_handler(self, callback: Callable):
        """Registra un handler para control de barrera"""
        self.on_barrier_request = callback
