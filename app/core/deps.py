from sqlalchemy.orm import Session
from app.core.database import SessionLocal

def obtener_bd():
    """
    Dependencia para obtener la sesión de base de datos
    """
    bd = SessionLocal()
    try:
        yield bd
    finally:
        bd.close()

# Mantener el nombre original para compatibilidad
get_db = obtener_bd