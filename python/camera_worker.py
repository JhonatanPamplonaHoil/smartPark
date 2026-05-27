from PyQt5.QtCore import QThread, pyqtSignal
import threading
import time


class CameraWorker(QThread):
    """Thread worker para leer datos del puerto serial y procesar frames"""
    
    def __init__(self, serial_port, frame_callback):
        super().__init__()
        self.serial_port = serial_port
        self.frame_callback = frame_callback
        self.running = True
        self.raw_buffer = bytearray()
        
    def run(self):
        """Ejecuta el thread de lectura"""
        while self.running:
            try:
                if not self.serial_port.is_open:
                    break
                
                # Leer bytes disponibles
                bytes_to_read = self.serial_port.in_waiting
                if bytes_to_read > 0:
                    temp_buffer = self.serial_port.read(bytes_to_read)
                    self.raw_buffer.extend(temp_buffer)
                    
                    # Procesar el buffer
                    self.process_stream()
                else:
                    time.sleep(0.01)  # Pequeña pausa para no usar 100% CPU
                    
            except Exception as e:
                print(f"Error en CameraWorker: {e}")
                break
    
    def process_stream(self):
        """Procesa el stream de datos buscando frames JPEG completos"""
        # Convertir buffer a bytes para búsqueda
        buffer_bytes = bytes(self.raw_buffer)
        
        # Delimitadores personalizados del Arduino
        inicio_marker = b"---INICIO_FOTO---\r\n"
        fin_marker = b"\r\n---FIN_FOTO---\r\n"
        
        idx_inicio = buffer_bytes.find(inicio_marker)
        idx_fin = buffer_bytes.find(fin_marker)
        
        if idx_inicio != -1 and idx_fin != -1 and idx_fin > idx_inicio:
            # Extraer datos de la imagen
            byte_inicio = idx_inicio + len(inicio_marker)
            length_imagen = idx_fin - byte_inicio
            
            if length_imagen > 0:
                try:
                    # Extraer los bytes JPEG
                    jpeg_bytes = self.raw_buffer[byte_inicio:byte_inicio + length_imagen]
                    
                    # Llamar al callback con los bytes de la imagen
                    self.frame_callback(bytes(jpeg_bytes))
                    
                except Exception as e:
                    print(f"Error procesando frame: {e}")
            
            # Limpiar el buffer hasta el final del marker
            del self.raw_buffer[0:idx_fin + len(fin_marker)]
            
        elif len(self.raw_buffer) > 100000:
            # Limpieza de seguridad si el buffer crece demasiado
            self.raw_buffer.clear()
    
    def stop(self):
        """Detiene el thread"""
        self.running = False
