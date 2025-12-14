"""
Runner principal para ejecutar todos los tests
"""
import pytest
import sys
import os

def ejecutar_tests():
    """
    Ejecutar todos los tests del proyecto HabitTrack
    """
    print("🧪 Iniciando tests de HabitTrack...")
    print("=" * 50)
    
    # Configurar path para imports
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    # Argumentos para pytest
    args = [
        "-v",  # Verbose
        "--tb=short",  # Traceback corto
        "--color=yes",  # Color en output
        "--durations=10",  # Mostrar tests más lentos
        "--cov=app",  # Coverage de la carpeta app
        "--cov-report=term-missing",  # Mostrar líneas no cubiertas
        "--cov-report=html",  # Generar reporte HTML
        "test/"  # Directorio de tests
    ]
    
    # Ejecutar tests
    exit_code = pytest.main(args)
    
    print("=" * 50)
    if exit_code == 0:
        print("✅ Todos los tests pasaron exitosamente!")
        print("📊 Reporte de coverage disponible en: htmlcov/index.html")
    else:
        print("❌ Algunos tests fallaron. Revisa el output anterior.")
    
    return exit_code


def ejecutar_tests_especificos(patron):
    """
    Ejecutar tests específicos basados en un patrón
    
    Args:
        patron (str): Patrón para filtrar tests (ej: "test_usuario", "TestCrud")
    """
    print(f"🧪 Ejecutando tests que coinciden con: {patron}")
    
    args = [
        "-v",
        "--tb=short",
        "--color=yes",
        "-k", patron,  # Filtrar por patrón
        "test/"
    ]
    
    return pytest.main(args)


def ejecutar_tests_coverage():
    """
    Ejecutar tests con coverage detallado
    """
    print("🧪 Ejecutando tests con coverage completo...")
    
    args = [
        "-v",
        "--tb=short", 
        "--color=yes",
        "--cov=app",
        "--cov-report=term-missing",
        "--cov-report=html",
        "--cov-fail-under=80",  # Fallar si coverage < 80%
        "test/"
    ]
    
    return pytest.main(args)


def ejecutar_tests_rapidos():
    """
    Ejecutar solo tests rápidos (sin setup completo de BD)
    """
    print("🧪 Ejecutando tests rápidos...")
    
    args = [
        "-v",
        "--tb=short",
        "--color=yes",
        "-m", "not slow",  # Excluir tests marcados como lentos
        "test/"
    ]
    
    return pytest.main(args)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Runner de tests para HabitTrack")
    parser.add_argument(
        "--tipo", 
        choices=["todos", "especificos", "coverage", "rapidos"],
        default="todos",
        help="Tipo de tests a ejecutar"
    )
    parser.add_argument(
        "--patron", 
        help="Patrón para filtrar tests específicos"
    )
    
    args = parser.parse_args()
    
    if args.tipo == "especificos":
        if not args.patron:
            print("❌ Debes proporcionar un patrón con --patron")
            sys.exit(1)
        exit_code = ejecutar_tests_especificos(args.patron)
    elif args.tipo == "coverage":
        exit_code = ejecutar_tests_coverage()
    elif args.tipo == "rapidos":
        exit_code = ejecutar_tests_rapidos()
    else:
        exit_code = ejecutar_tests()
    
    sys.exit(exit_code)