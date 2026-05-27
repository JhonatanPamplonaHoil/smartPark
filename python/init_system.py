#!/usr/bin/env python3
"""
smartPark - Script de Inicialización
Valida dependencias y configuración antes de arrancar el sistema.

Uso:
    python init_system.py
"""

import os
import sys
from pathlib import Path


def crear_estructura():
    """Crea las carpetas necesarias si no existen"""
    for carpeta in ["logs", "data", "calibration"]:
        Path(carpeta).mkdir(exist_ok=True)
        print(f"  OK Carpeta '{carpeta}' lista")


def verificar_env():
    """Verifica que .env exista y tenga los valores mínimos"""
    env_path = Path(".env")
    if not env_path.exists():
        print("  ERROR Archivo .env no encontrado")
        print("    Crea uno copiando .env.example:")
        print("    copy .env.example .env   (Windows)")
        return False

    from dotenv import load_dotenv
    load_dotenv()

    # Solo SUPABASE_URL y SUPABASE_KEY son obligatorios aquí.
    # ENDPOINT_CAM_A/B se leen dinámicamente desde configuracion_sistema en Supabase.
    requeridas = ["SUPABASE_URL", "SUPABASE_KEY"]

    todo_ok = True
    for var in requeridas:
        valor = os.getenv(var, "")
        if not valor or valor.startswith("tu-") or valor.startswith("https://tu-"):
            print(f"  ERROR {var} no está configurado correctamente en .env")
            todo_ok = False
        else:
            print(f"  OK {var} configurado")

    # Variables opcionales (con fallback en BD)
    opcionales = [
        ("HARDWARE_SERVER_PORT", "5000"),
        ("VIDEO_THRESHOLD",      "30"),
        ("MIN_PIXELS_OCCUPIED",  "100"),
    ]
    for var, default in opcionales:
        valor = os.getenv(var, default)
        print(f"  OK {var} = {valor}")

    return todo_ok


def verificar_dependencias():
    """Verifica que todas las dependencias estén instaladas"""
    paquetes = [
        ("PyQt5",    "PyQt5"),
        ("cv2",      "OpenCV (opencv-python)"),
        ("supabase", "Supabase"),
        ("flask",    "Flask"),
        ("serial",   "PySerial"),
        ("numpy",    "NumPy"),
        ("PIL",      "Pillow"),
        ("dotenv",   "python-dotenv"),
    ]

    todas_ok = True
    for modulo, nombre in paquetes:
        try:
            __import__(modulo)
            print(f"  OK {nombre}")
        except ImportError:
            print(f"  ERROR {nombre} — NO instalado")
            todas_ok = False

    if not todas_ok:
        print("\n  Instala las dependencias faltantes con:")
        print("  pip install -r requirements.txt")

    return todas_ok


def verificar_conexion_supabase():
    """Intenta conectarse a Supabase y leer la configuración"""
    try:
        from supabase_manager import SupabaseManager
        db = SupabaseManager()

        cam_a = db.get_configuracion("ENDPOINT_CAM_A")
        cam_b = db.get_configuracion("ENDPOINT_CAM_B")

        if cam_a:
            print(f"  OK ENDPOINT_CAM_A = {cam_a}")
        else:
            print("  WARN ENDPOINT_CAM_A no definido en configuracion_sistema")

        if cam_b:
            print(f"  OK ENDPOINT_CAM_B = {cam_b}")
        else:
            print("  WARN ENDPOINT_CAM_B no definido en configuracion_sistema")

        cajones = db.get_all_cajones()
        print(f"  OK {len(cajones)} cajones encontrados en BD")

        return True

    except Exception as e:
        print(f"  ERROR No se pudo conectar a Supabase: {e}")
        return False


def main():
    print("=" * 60)
    print("  smartPark - Inicialización del Sistema")
    print("=" * 60 + "\n")

    print("[1/4] Creando estructura de carpetas...")
    crear_estructura()
    print()

    print("[2/4] Verificando configuración (.env)...")
    if not verificar_env():
        print("\nERROR Configuración incompleta. Revisa el archivo .env")
        sys.exit(1)
    print()

    print("[3/4] Verificando dependencias Python...")
    if not verificar_dependencias():
        print("\nERROR Instala las dependencias faltantes antes de continuar")
        sys.exit(1)
    print()

    print("[4/4] Verificando conexión con Supabase...")
    if not verificar_conexion_supabase():
        print("\nWARN Sin conexión a Supabase — verifica SUPABASE_URL y SUPABASE_KEY")
        print("  El sistema puede seguir arrancando en modo local")
    print()

    print("=" * 60)
    print("  OK Sistema listo")
    print("=" * 60)
    print()
    print("  Para la GUI (cámaras por serial):")
    print("    python main.py")
    print()
    print("  Para el sistema headless (streams IP):")
    print("    python smartpark.py")


if __name__ == "__main__":
    main()
