#!/usr/bin/env python3
"""
smartPark - Script de Pruebas
Prueba la conexión a Supabase y las cámaras
"""

import sys
from supabase_manager import SupabaseManager
import cv2

def test_supabase():
    """Prueba conexión a Supabase"""
    print("\n[TEST] Conectando a Supabase...")
    try:
        db = SupabaseManager()
        
        # Obtener configuración
        cam_a = db.get_configuracion("ENDPOINT_CAM_A")
        cam_b = db.get_configuracion("ENDPOINT_CAM_B")
        
        print(f"  ✓ Cámara A: {cam_a}")
        print(f"  ✓ Cámara B: {cam_b}")
        
        # Obtener cajones
        cajones = db.get_all_cajones()
        print(f"  ✓ Cajones encontrados: {len(cajones)}")
        for cajon in cajones:
            print(f"    - {cajon['codigo']}")
        
        return db
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return None

def test_camaras(cam_a: str, cam_b: str):
    """Prueba conexión a las cámaras"""
    print("\n[TEST] Probando cámaras...")
    
    cameras = [
        ("CAM-A", cam_a),
        ("CAM-B", cam_b)
    ]
    
    for nombre, url in cameras:
        print(f"\n  {nombre}: {url}")
        try:
            cap = cv2.VideoCapture(url)
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                print(f"    ✓ Conectado")
                print(f"    ✓ Resolución: {frame.shape[1]}x{frame.shape[0]}")
            else:
                print(f"    ✗ No se pudo leer frame")
        except Exception as e:
            print(f"    ✗ Error: {e}")

def test_hardware_server():
    """Prueba el servidor de hardware"""
    print("\n[TEST] Servidor de hardware...")
    print("  El servidor estará disponible en:")
    print("  - http://localhost:5000/health")
    print("  - http://localhost:5000/sensor/vehicle-detected")
    print("  - http://localhost:5000/control/barrier/open")

def main():
    print("="*60)
    print("smartPark - Suite de Pruebas")
    print("="*60)
    
    # Test Supabase
    db = test_supabase()
    if not db:
        print("\n✗ No se puede continuar sin Supabase")
        sys.exit(1)
    
    # Test Cámaras
    cam_a = db.get_configuracion("ENDPOINT_CAM_A")
    cam_b = db.get_configuracion("ENDPOINT_CAM_B")
    if cam_a and cam_b:
        test_camaras(cam_a, cam_b)
    
    # Test Hardware Server
    test_hardware_server()
    
    print("\n" + "="*60)
    print("✓ Pruebas completadas")
    print("="*60)
    print("\nPara iniciar el sistema completo:")
    print("  python smartpark.py")

if __name__ == "__main__":
    main()
