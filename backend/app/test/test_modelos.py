"""
Tests para los modelos SQLAlchemy
"""
import pytest
from sqlalchemy.exc import IntegrityError
from datetime import datetime

from app.models.user import User
from app.models.habito import Habito
from app.models.logro import Logro
from app.models.racha import Racha
from app.models.recordatorio import Recordatorio
from app.models.registro_diario import RegistroDiario
from app.models.user_logro import UserLogro


class TestModeloUsuario:
    """Tests para el modelo User"""

    def test_crear_usuario_valido(self, db_session, cleanup_db):
        """Test crear usuario con datos válidos"""
        usuario = User(
            nombre_U="Juan Pérez",
            email_U="juan@example.com",
            contrasenia_U="hashed_password"
        )
        db_session.add(usuario)
        db_session.commit()
        
        assert usuario.usuario_id is not None
        assert usuario.nombre_U == "Juan Pérez"
        assert usuario.email_U == "juan@example.com"
        assert usuario.fecha_registro_U is not None

    def test_email_unico(self, db_session, cleanup_db):
        """Test que el email debe ser único"""
        # Crear primer usuario
        usuario1 = User(
            nombre_U="Usuario 1",
            email_U="test@example.com",
            contrasenia_U="password1"
        )
        db_session.add(usuario1)
        db_session.commit()

        # Intentar crear segundo usuario con mismo email
        usuario2 = User(
            nombre_U="Usuario 2",
            email_U="test@example.com",
            contrasenia_U="password2"
        )
        db_session.add(usuario2)
        
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_campos_requeridos_usuario(self, db_session):
        """Test que los campos requeridos no pueden ser nulos"""
        with pytest.raises(IntegrityError):
            usuario = User(nombre_U=None, email_U="test@example.com")
            db_session.add(usuario)
            db_session.commit()


class TestModeloHabito:
    """Tests para el modelo Habito"""

    def test_crear_habito_valido(self, db_session, cleanup_db):
        """Test crear hábito con datos válidos"""
        # Primero crear un usuario
        usuario = User(
            nombre_U="Test User",
            email_U="test@example.com",
            contrasenia_U="password"
        )
        db_session.add(usuario)
        db_session.commit()

        # Crear hábito
        habito = Habito(
            usuario_id=usuario.usuario_id,
            nombre_H="Ejercicio",
            descripcion_H="Hacer ejercicio diario",
            categoria_H="Salud",
            objetivo_diario_H=1
        )
        db_session.add(habito)
        db_session.commit()

        assert habito.habito_id is not None
        assert habito.nombre_H == "Ejercicio"
        assert habito.activo_H == True  # Default value
        assert habito.fecha_creacion_H is not None

    def test_relacion_usuario_habito(self, db_session, cleanup_db):
        """Test relación entre usuario y hábito"""
        usuario = User(
            nombre_U="Test User",
            email_U="test@example.com",
            contrasenia_U="password"
        )
        db_session.add(usuario)
        db_session.commit()

        habito = Habito(
            usuario_id=usuario.usuario_id,
            nombre_H="Leer",
            descripcion_H="Leer 30 minutos",
            objetivo_diario_H=30
        )
        db_session.add(habito)
        db_session.commit()

        # Verificar relación
        assert habito.usuario_id == usuario.usuario_id

    def test_habito_sin_usuario_invalido(self, db_session):
        """Test que no se puede crear hábito sin usuario válido"""
        habito = Habito(
            usuario_id=999,  # Usuario que no existe
            nombre_H="Test",
            descripcion_H="Test",
            objetivo_diario_H=1
        )
        db_session.add(habito)
        
        with pytest.raises(IntegrityError):
            db_session.commit()


class TestModeloLogro:
    """Tests para el modelo Logro"""

    def test_crear_logro_valido(self, db_session, cleanup_db):
        """Test crear logro con datos válidos"""
        logro = Logro(
            nombre_L="Primera Semana",
            descripcion_L="Completar 7 días seguidos",
            criterio_L="7_dias_seguidos",
            icono_L="🏆"
        )
        db_session.add(logro)
        db_session.commit()

        assert logro.logro_id is not None
        assert logro.nombre_L == "Primera Semana"
        assert logro.criterio_L == "7_dias_seguidos"

    def test_logro_campos_opcionales(self, db_session, cleanup_db):
        """Test que los campos opcionales pueden ser None"""
        logro = Logro(
            nombre_L="Constancia",
            criterio_L="30_dias_seguidos"
        )
        db_session.add(logro)
        db_session.commit()

        assert logro.descripcion_L is None
        assert logro.icono_L is None


class TestModeloRacha:
    """Tests para el modelo Racha"""

    def test_crear_racha_valida(self, db_session, cleanup_db):
        """Test crear racha con datos válidos"""
        # Crear usuario y hábito primero
        usuario = User(
            nombre_U="Test User",
            email_U="test@example.com",
            contrasenia_U="password"
        )
        db_session.add(usuario)
        db_session.commit()

        habito = Habito(
            usuario_id=usuario.usuario_id,
            nombre_H="Test Habit",
            descripcion_H="Test",
            objetivo_diario_H=1
        )
        db_session.add(habito)
        db_session.commit()

        # Crear racha
        racha = Racha(
            habito_id=habito.habito_id
        )
        db_session.add(racha)
        db_session.commit()

        assert racha.racha_id is not None
        assert racha.habito_id == habito.habito_id
        assert racha.dias_consecutivos == 0  # Default value
        assert racha.inicio_racha is not None
        assert racha.fin_racha is None


class TestModeloRecordatorio:
    """Tests para el modelo Recordatorio"""

    def test_crear_recordatorio_valido(self, db_session, cleanup_db):
        """Test crear recordatorio con datos válidos"""
        # Crear usuario y hábito primero
        usuario = User(
            nombre_U="Test User",
            email_U="test@example.com",
            contrasenia_U="password"
        )
        db_session.add(usuario)
        db_session.commit()

        habito = Habito(
            usuario_id=usuario.usuario_id,
            nombre_H="Test Habit",
            descripcion_H="Test",
            objetivo_diario_H=1
        )
        db_session.add(habito)
        db_session.commit()

        # Crear recordatorio
        recordatorio = Recordatorio(
            habito_id=habito.habito_id,
            mensaje_R="¡Hora de hacer ejercicio!"
        )
        db_session.add(recordatorio)
        db_session.commit()

        assert recordatorio.recordatorio_id is not None
        assert recordatorio.mensaje_R == "¡Hora de hacer ejercicio!"
        assert recordatorio.activo_R == True  # Default value


class TestModeloRegistroDiario:
    """Tests para el modelo RegistroDiario"""

    def test_crear_registro_diario_valido(self, db_session, cleanup_db):
        """Test crear registro diario con datos válidos"""
        # Crear usuario y hábito primero
        usuario = User(
            nombre_U="Test User",
            email_U="test@example.com",
            contrasenia_U="password"
        )
        db_session.add(usuario)
        db_session.commit()

        habito = Habito(
            usuario_id=usuario.usuario_id,
            nombre_H="Test Habit",
            descripcion_H="Test",
            objetivo_diario_H=1
        )
        db_session.add(habito)
        db_session.commit()

        # Crear registro diario
        registro = RegistroDiario(
            habito_id=habito.habito_id,
            notas_RD="Ejercicio completado"
        )
        db_session.add(registro)
        db_session.commit()

        assert registro.registro_id is not None
        assert registro.notas_RD == "Ejercicio completado"
        assert registro.cumplido_RD == False  # Default value
        assert registro.fecha_RD is not None


class TestModeloUserLogro:
    """Tests para el modelo UserLogro"""

    def test_crear_user_logro_valido(self, db_session, cleanup_db):
        """Test crear user logro con datos válidos"""
        # Crear usuario
        usuario = User(
            nombre_U="Test User",
            email_U="test@example.com",
            contrasenia_U="password"
        )
        db_session.add(usuario)
        db_session.commit()

        # Crear logro
        logro = Logro(
            nombre_L="Test Achievement",
            criterio_L="test_criteria"
        )
        db_session.add(logro)
        db_session.commit()

        # Crear relación user-logro
        user_logro = UserLogro(
            usuario_id=usuario.usuario_id,
            logro_id=logro.logro_id
        )
        db_session.add(user_logro)
        db_session.commit()

        assert user_logro.usuario_logro_id is not None
        assert user_logro.usuario_id == usuario.usuario_id
        assert user_logro.logro_id == logro.logro_id
        assert user_logro.fecha_obtenido is not None

    def test_user_logro_unico(self, db_session, cleanup_db):
        """Test que un usuario no puede tener el mismo logro dos veces"""
        # Crear usuario y logro
        usuario = User(
            nombre_U="Test User",
            email_U="test@example.com",
            contrasenia_U="password"
        )
        logro = Logro(
            nombre_L="Test Achievement",
            criterio_L="test_criteria"
        )
        db_session.add_all([usuario, logro])
        db_session.commit()

        # Crear primera relación
        user_logro1 = UserLogro(
            usuario_id=usuario.usuario_id,
            logro_id=logro.logro_id
        )
        db_session.add(user_logro1)
        db_session.commit()

        # Intentar crear segunda relación idéntica
        user_logro2 = UserLogro(
            usuario_id=usuario.usuario_id,
            logro_id=logro.logro_id
        )
        db_session.add(user_logro2)
        
        # Esto debería fallar por restricción de unicidad
        with pytest.raises(IntegrityError):
            db_session.commit()