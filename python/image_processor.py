import numpy as np
from PIL import Image


class ImageProcessor:
    """Procesamiento de imágenes para detección de espacios ocupados"""
    
    # Umbral de detección (ajustable)
    THRESHOLD = 60
    
    def check_space_occupied(self, current_frame, base_frame, area_rect):
        """
        Verifica si un espacio está ocupado comparando diferencias de píxeles.
        
        Args:
            current_frame: Imagen PIL actual
            base_frame: Imagen PIL de referencia (estacionamiento vacío)
            area_rect: Tupla (x, y, x2, y2) del área a analizar
        
        Returns:
            bool: True si está ocupado, False si está libre
        """
        try:
            # Convertir a numpy arrays en escala de grises
            current_gray = np.array(current_frame.convert("L"), dtype=np.float32)
            base_gray = np.array(base_frame.convert("L"), dtype=np.float32)
            
            # Extraer región de interés
            x, y, x2, y2 = area_rect
            
            # Validar límites
            x = max(0, min(x, current_gray.shape[1] - 1))
            y = max(0, min(y, current_gray.shape[0] - 1))
            x2 = max(0, min(x2, current_gray.shape[1]))
            y2 = max(0, min(y2, current_gray.shape[0]))
            
            if x >= x2 or y >= y2:
                return False
            
            # Recortar regiones
            current_region = current_gray[y:y2, x:x2]
            base_region = base_gray[y:y2, x:x2]
            
            # Calcular diferencia absoluta
            diff = np.abs(current_region - base_region)
            
            # Muestreo cada 3 píxeles para velocidad (como el código VB.NET)
            sampled_diff = diff[::3, ::3]
            
            # Calcular promedio de cambio
            avg_change = np.mean(sampled_diff)
            
            # Comparar con umbral
            return avg_change > self.THRESHOLD
            
        except Exception as e:
            print(f"Error en check_space_occupied: {e}")
            return False
    
    def get_image_difference(self, img1, img2):
        """
        Calcula el mapa de diferencias entre dos imágenes.
        Útil para debugging visual.
        """
        try:
            arr1 = np.array(img1.convert("L"), dtype=np.float32)
            arr2 = np.array(img2.convert("L"), dtype=np.float32)
            
            diff = np.abs(arr1 - arr2)
            # Normalizar a 0-255
            diff_normalized = (diff / diff.max() * 255).astype(np.uint8)
            
            return Image.fromarray(diff_normalized, mode='L')
            
        except Exception as e:
            print(f"Error en get_image_difference: {e}")
            return None
