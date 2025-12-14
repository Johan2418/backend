"""
Tests para los esquemas Pydantic
"""
import pytest
from datetime import datetime
from pydantic import ValidationError

from app.schemas.user import UserBase, UserCreate, UserResponse
from app.schemas.habito import HabitoBase, HabitoResponse
from app.schemas.logro import LogroBase, LogroResponse
from app.schemas.racha import RachaBase, RachaResponse
from app.schemas.recordatorio import RecordatorioBase, RecordatorioResponse
from app.schemas.registro_diario import RegistroDiarioBase, RegistroDiarioResponse
from app.schemas.user_logro import UserLogroBase, UserLogroResponse


class TestEsquemasUsuario:
    """Tests para esquemas de usuario"""

    def test_user_base_valido(self):
        """Test crear UserBase con datos válidos"""
        user_data = {
            "nombre_U": "Juan Pérez",
            "email_U": "juan@example.com"
        }
        user = UserBase(**user_data)
        assert user.nombre_U == "Juan Pérez"
        assert user.email_U == "juan@example.com"

    def test_user_create_valido(self):
        """Test crear UserCreate con datos válidos"""
        user_data = {
            "nombre_U": "María García",
            "email_U": "maria@example.com",
            "contrasenia": "password123"
        }
        user = UserCreate(**user_data)
        assert user.nombre_U == "María García"
        assert user.email_U == "maria@example.com"
        assert user.contrasenia == "password123"

    def test_user_response_valido(self):
        """Test crear UserResponse con datos válidos"""
        user_data = {
            "nombre_U": "Carlos López",
            "email_U": "carlos@example.com",
            "usuario_id": 1,
            "fecha_registro_U": datetime.now()
        }
        user = UserResponse(**user_data)
        assert user.usuario_id == 1
        assert isinstance(user.fecha_registro_U, datetime)

    def test_user_email_invalido(self):
        """Test validación de email inválido"""
        with pytest.raises(ValidationError):
            UserBase(nombre_U="Test", email_U="email_invalido")

    def test_user_campos_requeridos(self):
        """Test campos requeridos"""
        with pytest.raises(ValidationError):
            UserBase(nombre_U="Test")  # falta email_U


class TestEsquemasHabito:
    """Tests para esquemas de hábito"""

    def test_habito_base_valido(self):
        """Test crear HabitoBase con datos válidos"""
        habito_data = {
            "usuario_id": 1,
            "nombre_H": "Ejercicio",
            "descripcion_H": "Hacer ejercicio diario",
            "categoria_H": "Salud",
            "objetivo_diario_H": 1
        }
        habito = HabitoBase(**habito_data)
        assert habito.usuario_id == 1
        assert habito.nombre_H == "Ejercicio"
        assert habito.objetivo_diario_H == 1

    def test_habito_campos_opcionales(self):
        """Test campos opcionales en hábito"""
        habito_data = {
            "usuario_id": 1,
            "nombre_H": "Leer",
            "descripcion_H": "Leer libros",
            "objetivo_diario_H": 30
        }
        habito = HabitoBase(**habito_data)
        assert habito.categoria_H is None

    def test_habito_response_valido(self):
        """Test HabitoResponse con datos válidos"""
        habito_data = {
            "usuario_id": 1,
            "nombre_H": "Meditación",
            "descripcion_H": "Meditar 10 minutos",
            "categoria_H": "Bienestar",
            "objetivo_diario_H": 1,
            "habito_id": 1,
            "activo_H": True,
            "fecha_creacion_H": datetime.now()
        }
        habito = HabitoResponse(**habito_data)
        assert habito.habito_id == 1
        assert habito.activo_H == True


class TestEsquemasLogro:
    """Tests para esquemas de logro"""

    def test_logro_base_valido(self):
        """Test crear LogroBase con datos válidos"""
        logro_data = {
            "nombre_L": "Primera Semana",
            "descripcion_L": "Completar 7 días seguidos",
            "criterio_L": "7_dias_seguidos",
            "icono_L": "🏆"
        }
        logro = LogroBase(**logro_data)
        assert logro.nombre_L == "Primera Semana"
        assert logro.criterio_L == "7_dias_seguidos"

    def test_logro_campos_opcionales(self):
        """Test campos opcionales en logro"""
        logro_data = {
            "nombre_L": "Constancia",
            "criterio_L": "30_dias_seguidos"
        }
        logro = LogroBase(**logro_data)
        assert logro.descripcion_L is None
        assert logro.icono_L is None


class TestEsquemasRacha:
    """Tests para esquemas de racha"""

    def test_racha_base_valido(self):
        """Test crear RachaBase con datos válidos"""
        racha_data = {
            "habito_id": 1
        }
        racha = RachaBase(**racha_data)
        assert racha.habito_id == 1

    def test_racha_response_valido(self):
        """Test RachaResponse con datos válidos"""
        racha_data = {
            "habito_id": 1,
            "racha_id": 1,
            "inicio_racha": datetime.now(),
            "fin_racha": None,
            "dias_consecutivos": 5
        }
        racha = RachaResponse(**racha_data)
        assert racha.racha_id == 1
        assert racha.dias_consecutivos == 5
        assert racha.fin_racha is None


class TestEsquemasRecordatorio:
    """Tests para esquemas de recordatorio"""

    def test_recordatorio_base_valido(self):
        """Test crear RecordatorioBase con datos válidos"""
        recordatorio_data = {
            "habito_id": 1,
            "mensaje_R": "¡Hora de hacer ejercicio!"
        }
        recordatorio = RecordatorioBase(**recordatorio_data)
        assert recordatorio.habito_id == 1
        assert recordatorio.mensaje_R == "¡Hora de hacer ejercicio!"

    def test_recordatorio_response_valido(self):
        """Test RecordatorioResponse con datos válidos"""
        recordatorio_data = {
            "habito_id": 1,
            "mensaje_R": "¡No olvides meditar!",
            "recordatorio_id": 1,
            "activo_R": True
        }
        recordatorio = RecordatorioResponse(**recordatorio_data)
        assert recordatorio.recordatorio_id == 1
        assert recordatorio.activo_R == True


class TestEsquemasRegistroDiario:
    """Tests para esquemas de registro diario"""

    def test_registro_diario_base_valido(self):
        """Test crear RegistroDiarioBase con datos válidos"""
        registro_data = {
            "habito_id": 1,
            "notas_RD": "Ejercicio completado"
        }
        registro = RegistroDiarioBase(**registro_data)
        assert registro.habito_id == 1
        assert registro.notas_RD == "Ejercicio completado"

    def test_registro_diario_campos_opcionales(self):
        """Test campos opcionales en registro diario"""
        registro_data = {
            "habito_id": 1
        }
        registro = RegistroDiarioBase(**registro_data)
        assert registro.notas_RD is None

    def test_registro_diario_response_valido(self):
        """Test RegistroDiarioResponse con datos válidos"""
        registro_data = {
            "habito_id": 1,
            "notas_RD": "Ejercicio completado exitosamente",
            "registro_id": 1,
            "fecha_RD": datetime.now(),
            "cumplido_RD": True
        }
        registro = RegistroDiarioResponse(**registro_data)
        assert registro.registro_id == 1
        assert registro.cumplido_RD == True


class TestEsquemasUserLogro:
    """Tests para esquemas de user logro"""

    def test_user_logro_base_valido(self):
        """Test crear UserLogroBase con datos válidos"""
        user_logro_data = {
            "usuario_id": 1,
            "logro_id": 1
        }
        user_logro = UserLogroBase(**user_logro_data)
        assert user_logro.usuario_id == 1
        assert user_logro.logro_id == 1

    def test_user_logro_response_valido(self):
        """Test UserLogroResponse con datos válidos"""
        user_logro_data = {
            "usuario_id": 1,
            "logro_id": 1,
            "usuario_logro_id": 1,
            "fecha_obtenido": datetime.now()
        }
        user_logro = UserLogroResponse(**user_logro_data)
        assert user_logro.usuario_logro_id == 1
        assert isinstance(user_logro.fecha_obtenido, datetime)