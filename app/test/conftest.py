"""
Configuración para tests de la aplicación HabitTrack
"""
import pytest
import tempfile
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from app.core.database import Base
from app.core.deps import get_db

# Base de datos de prueba en memoria
SQLALCHEMY_DATABASE_URL_TEST = "sqlite:///./test_habittrack.db"

engine_test = create_engine(
    SQLALCHEMY_DATABASE_URL_TEST, 
    connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

def override_get_db():
    """
    Override de la dependencia get_db para usar la BD de prueba
    """
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Override de la dependencia
app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session")
def setup_test_db():
    """
    Crear las tablas de prueba antes de ejecutar tests
    """
    Base.metadata.create_all(bind=engine_test)
    yield
    Base.metadata.drop_all(bind=engine_test)
    # Eliminar archivo de BD de prueba
    if os.path.exists("./test_habittrack.db"):
        os.remove("./test_habittrack.db")

@pytest.fixture
def client():
    """
    Cliente de prueba de FastAPI
    """
    return TestClient(app)

@pytest.fixture
def db_session():
    """
    Sesión de BD de prueba
    """
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def cleanup_db(db_session):
    """
    Limpiar datos de prueba después de cada test
    """
    yield
    # Limpiar todas las tablas usando SQLAlchemy
    from sqlalchemy import text
    db_session.execute(text("DELETE FROM user_logro"))
    db_session.execute(text("DELETE FROM registros_diarios"))
    db_session.execute(text("DELETE FROM recordatorios")) 
    db_session.execute(text("DELETE FROM rachas"))
    db_session.execute(text("DELETE FROM habitos"))
    db_session.execute(text("DELETE FROM logros"))
    db_session.execute(text("DELETE FROM users"))
    db_session.commit()

# Datos de prueba
USUARIO_PRUEBA = {
    "nombre_U": "Usuario Prueba",
    "email_U": "prueba@example.com",
    "contrasenia": "password123"
}

HABITO_PRUEBA = {
    "usuario_id": 1,
    "nombre_H": "Ejercicio",
    "descripcion_H": "Hacer ejercicio diario",
    "categoria_H": "Salud",
    "objetivo_diario_H": 1
}

LOGRO_PRUEBA = {
    "nombre_L": "Primera Semana",
    "descripcion_L": "Completar 7 días seguidos",
    "criterio_L": "7_dias_seguidos",
    "icono_L": "🏆"
}