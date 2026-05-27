#!/usr/bin/env python3
"""
Script de verificación de instalación para smartPark
Verifica que todas las dependencias estén instaladas correctamente
"""

import sys


def check_dependencies():
    """Verifica que todas las dependencias estén instaladas"""
    print("=" * 60)
    print("Verificando dependencias de smartPark...")
    print("=" * 60)
    
    dependencies = {
        'PyQt5': 'GUI Framework',
        'serial': 'Comunicación Serial',
        'PIL': 'Procesamiento de Imágenes',
        'numpy': 'Operaciones Numéricas'
    }
    
    all_ok = True
    
    for package, description in dependencies.items():
        try:
            __import__(package)
            print(f"✓ {package:15} - {description:30} [OK]")
        except ImportError:
            print(f"✗ {package:15} - {description:30} [FALTA]")
            all_ok = False
    
    print("=" * 60)
    
    if all_ok:
        print("\n✓ Todas las dependencias están instaladas correctamente!")
        print("\nPara ejecutar la aplicación, usa:")
        print("  python main.py")
        return True
    else:
        print("\n✗ Faltan algunas dependencias. Instálalas con:")
        print("  pip install -r requirements.txt")
        return False


if __name__ == "__main__":
    success = check_dependencies()
    sys.exit(0 if success else 1)
