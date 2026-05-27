"""
smartPark - Sistema de Detección de Espacios Inteligente
Módulo de procesamiento de video y detección de ocupación
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass


@dataclass
class ROI:
    """Región de Interés (Cajón)"""
    codigo: str  # Ej: "A-01"
    x: int
    y: int
    width: int
    height: int
    
    def get_rect(self) -> Tuple[int, int, int, int]:
        """Retorna (x, y, x+width, y+height)"""
        return (self.x, self.y, self.x + self.width, self.y + self.height)


class VideoProcessor:
    """Procesador de video con Background Subtraction"""
    
    def __init__(self, threshold: int = 30, min_pixels_occupied: int = 100):
        """
        Args:
            threshold: Umbral de diferencia para detectar cambios (0-255)
            min_pixels_occupied: Mínimo de píxeles que deben cambiar para marcar ocupado
        """
        self.threshold = threshold
        self.min_pixels_occupied = min_pixels_occupied
        
        # BackgroundSubtractor de MOG2 (Mixture of Gaussians)
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            detectShadows=True,
            varThreshold=20
        )
        
        # Kernel para operaciones morfológicas
        self.kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        
        self.base_frame = None
        self.roi_map: Dict[str, ROI] = {}
        self.roi_states: Dict[str, bool] = {}  # True = ocupado
        
    def load_base_frame(self, frame_path: str):
        """Carga una imagen base como referencia"""
        self.base_frame = cv2.imread(frame_path)
        if self.base_frame is None:
            raise ValueError(f"No se pudo cargar la imagen: {frame_path}")
        self.base_frame = cv2.cvtColor(self.base_frame, cv2.COLOR_BGR2GRAY)
        self.base_frame = cv2.GaussianBlur(self.base_frame, (21, 21), 0)
        
    def capture_base_frame_from_stream(self, stream_url: str):
        """Captura la primera frame de un stream como imagen base"""
        cap = cv2.VideoCapture(stream_url)
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            raise ValueError(f"No se pudo conectar al stream: {stream_url}")
        
        self.base_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        self.base_frame = cv2.GaussianBlur(self.base_frame, (21, 21), 0)
        
    def add_roi(self, codigo: str, x: int, y: int, width: int, height: int):
        """Agrega una región de interés (cajón)"""
        roi = ROI(codigo=codigo, x=x, y=y, width=width, height=height)
        self.roi_map[codigo] = roi
        self.roi_states[codigo] = False  # Inicialmente libre
        
    def detect_occupancy(self, frame: np.ndarray) -> Dict[str, bool]:
        """
        Detecta ocupación en cada ROI usando Background Subtraction
        
        Args:
            frame: Frame en BGR del video
            
        Returns:
            Dict con {codigo_cajon: bool_ocupado}
        """
        if self.base_frame is None:
            raise ValueError("No se ha capturado una imagen base")
        
        # Convertir a escala de grises
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)
        
        # Calcular diferencia absoluta con la imagen base
        frame_delta = cv2.absdiff(self.base_frame, gray)
        
        # Aplicar umbral
        thresh = cv2.threshold(frame_delta, self.threshold, 255, cv2.THRESH_BINARY)[1]
        
        # Operaciones morfológicas para limpiar ruido
        thresh = cv2.dilate(thresh, self.kernel, iterations=2)
        thresh = cv2.erode(thresh, self.kernel, iterations=1)
        
        # Analizar cada ROI
        results = {}
        for codigo, roi in self.roi_map.items():
            x, y, x2, y2 = roi.get_rect()
            
            # Recortar la región de interés
            roi_thresh = thresh[y:y2, x:x2]
            
            # Contar píxeles blancos (cambio)
            white_pixels = cv2.countNonZero(roi_thresh)
            roi_area = roi.width * roi.height
            
            # Marcar como ocupado si supera el porcentaje mínimo
            ocupado = white_pixels > self.min_pixels_occupied
            results[codigo] = ocupado
            self.roi_states[codigo] = ocupado
            
        return results
    
    def draw_rois(self, frame: np.ndarray, ocupancy_states: Dict[str, bool]) -> np.ndarray:
        """Dibuja los ROIs sobre el frame con colores según estado"""
        frame_copy = frame.copy()
        
        for codigo, roi in self.roi_map.items():
            x, y, x2, y2 = roi.get_rect()
            
            # Color: verde si está libre, rojo si está ocupado
            color = (0, 255, 0) if not ocupancy_states.get(codigo, False) else (0, 0, 255)
            
            # Dibujar rectángulo
            cv2.rectangle(frame_copy, (x, y), (x2, y2), color, 2)
            
            # Dibujar texto
            text = f"{codigo}: {'OCUPADO' if ocupancy_states.get(codigo) else 'LIBRE'}"
            cv2.putText(frame_copy, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, color, 2)
        
        return frame_copy
