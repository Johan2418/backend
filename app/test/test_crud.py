"""
Tests para las funciones CRUD
"""
import pytest
from datetime import datetime

from app.crud import user as crud_usuario
from app.crud import habito as crud_habito
from app.crud import logro as crud_logro
from app.crud import racha as crud_racha
from app.crud import recordatorio as crud_recordatorio
from app.crud import registro_diario as crud_registro
from app.crud import user_logro as crud_user_logro

from app.schemas.user import UserCreate
from app.schemas.habito import HabitoBase
from app.schemas.logro import LogroBase
from app.schemas.racha import RachaBase
from app.schemas.recordatorio import RecordatorioBase
from app.schemas.registro_diario import RegistroDiarioBase
from app.schemas.user_logro import UserLogroBase

from test.conftest import USUARIO_PRUEBA, HABITO_PRUEBA, LOGRO_PRUEBA


class TestCrudUsuario:
    """Tests para CRUD de usuarios"""

    def test_crear_usuario(self, db_session, cleanup_db):
        """Test crear usuario mediante CRUD"""
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        assert usuario.nombre_U == USUARIO_PRUEBA["nombre_U"]
        assert usuario.email_U == USUARIO_PRUEBA["email_U"]
        assert usuario.usuario_id is not None
        # La contraseña debe estar hasheada
        assert usuario.contrasenia_U != USUARIO_PRUEBA["contrasenia"]

    def test_obtener_usuario_por_id(self, db_session, cleanup_db):
        """Test obtener usuario por ID"""
        # Crear usuario
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario_creado = crud_usuario.crear_usuario(db_session, usuario_data)
        
        # Obtener usuario
        usuario_obtenido = crud_usuario.obtener_usuario(db_session, usuario_creado.usuario_id)
        
        assert usuario_obtenido is not None
        assert usuario_obtenido.usuario_id == usuario_creado.usuario_id
        assert usuario_obtenido.email_U == USUARIO_PRUEBA["email_U"]

    def test_obtener_usuario_por_email(self, db_session, cleanup_db):
        """Test obtener usuario por email"""
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario_creado = crud_usuario.crear_usuario(db_session, usuario_data)
        
        usuario_obtenido = crud_usuario.obtener_usuario_por_email(db_session, USUARIO_PRUEBA["email_U"])
        
        assert usuario_obtenido is not None
        assert usuario_obtenido.usuario_id == usuario_creado.usuario_id

    def test_obtener_usuarios(self, db_session, cleanup_db):
        """Test obtener lista de usuarios"""
        # Crear varios usuarios
        for i in range(3):
            usuario_data = UserCreate(
                nombre_U=f"Usuario {i}",
                email_U=f"user{i}@example.com",
                contrasenia="password123"
            )
            crud_usuario.crear_usuario(db_session, usuario_data)
        
        usuarios = crud_usuario.obtener_usuarios(db_session)
        assert len(usuarios) == 3

    def test_actualizar_usuario(self, db_session, cleanup_db):
        """Test actualizar usuario"""
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario_creado = crud_usuario.crear_usuario(db_session, usuario_data)
        
        actualizacion = {"nombre_U": "Nombre Actualizado"}
        usuario_actualizado = crud_usuario.actualizar_usuario(
            db_session, usuario_creado.usuario_id, actualizacion
        )
        
        assert usuario_actualizado.nombre_U == "Nombre Actualizado"
        assert usuario_actualizado.email_U == USUARIO_PRUEBA["email_U"]

    def test_eliminar_usuario(self, db_session, cleanup_db):
        """Test eliminar usuario"""
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario_creado = crud_usuario.crear_usuario(db_session, usuario_data)
        
        resultado = crud_usuario.eliminar_usuario(db_session, usuario_creado.usuario_id)
        assert resultado == True
        
        # Verificar que ya no existe
        usuario_eliminado = crud_usuario.obtener_usuario(db_session, usuario_creado.usuario_id)
        assert usuario_eliminado is None

    def test_verificar_contrasenia(self):
        """Test verificar contraseña"""
        contrasenia_plana = "password123"
        hash_contrasenia = crud_usuario.obtener_hash_contrasenia(contrasenia_plana)
        
        assert crud_usuario.verificar_contrasenia(contrasenia_plana, hash_contrasenia) == True
        assert crud_usuario.verificar_contrasenia("wrong_password", hash_contrasenia) == False


class TestCrudHabito:
    """Tests para CRUD de hábitos"""

    def test_crear_habito(self, db_session, cleanup_db):
        """Test crear hábito mediante CRUD"""
        # Primero crear usuario
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        # Crear hábito
        habito_data = HabitoBase(**{**HABITO_PRUEBA, "usuario_id": usuario.usuario_id})
        habito = crud_habito.crear_habito(db_session, habito_data)
        
        assert habito.nombre_H == HABITO_PRUEBA["nombre_H"]
        assert habito.usuario_id == usuario.usuario_id
        assert habito.habito_id is not None

    def test_obtener_habitos_por_usuario(self, db_session, cleanup_db):
        """Test obtener hábitos de un usuario"""
        # Crear usuario
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        # Crear varios hábitos
        for i in range(2):
            habito_data = HabitoBase(
                usuario_id=usuario.usuario_id,
                nombre_H=f"Hábito {i}",
                descripcion_H=f"Descripción {i}",
                objetivo_diario_H=1
            )
            crud_habito.crear_habito(db_session, habito_data)
        
        habitos = crud_habito.obtener_habitos_por_usuario(db_session, usuario.usuario_id)
        assert len(habitos) == 2

    def test_activar_desactivar_habito(self, db_session, cleanup_db):
        """Test activar y desactivar hábito"""
        # Crear usuario y hábito
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        habito_data = HabitoBase(**{**HABITO_PRUEBA, "usuario_id": usuario.usuario_id})
        habito = crud_habito.crear_habito(db_session, habito_data)
        
        # Desactivar
        habito_desactivado = crud_habito.desactivar_habito(db_session, habito.habito_id)
        assert habito_desactivado.activo_H == False
        
        # Activar
        habito_activado = crud_habito.activar_habito(db_session, habito.habito_id)
        assert habito_activado.activo_H == True


class TestCrudLogro:
    """Tests para CRUD de logros"""

    def test_crear_logro(self, db_session, cleanup_db):
        """Test crear logro mediante CRUD"""
        logro_data = LogroBase(**LOGRO_PRUEBA)
        logro = crud_logro.crear_logro(db_session, logro_data)
        
        assert logro.nombre_L == LOGRO_PRUEBA["nombre_L"]
        assert logro.criterio_L == LOGRO_PRUEBA["criterio_L"]
        assert logro.logro_id is not None

    def test_obtener_logros(self, db_session, cleanup_db):
        """Test obtener lista de logros"""
        # Crear varios logros
        for i in range(3):
            logro_data = LogroBase(
                nombre_L=f"Logro {i}",
                criterio_L=f"criterio_{i}"
            )
            crud_logro.crear_logro(db_session, logro_data)
        
        logros = crud_logro.obtener_logros(db_session)
        assert len(logros) == 3

    def test_actualizar_logro(self, db_session, cleanup_db):
        """Test actualizar logro"""
        logro_data = LogroBase(**LOGRO_PRUEBA)
        logro = crud_logro.crear_logro(db_session, logro_data)
        
        actualizacion = {"descripcion_L": "Nueva descripción"}
        logro_actualizado = crud_logro.actualizar_logro(db_session, logro.logro_id, actualizacion)
        
        assert logro_actualizado.descripcion_L == "Nueva descripción"


class TestCrudRacha:
    """Tests para CRUD de rachas"""

    def test_crear_racha(self, db_session, cleanup_db):
        """Test crear racha mediante CRUD"""
        # Crear usuario y hábito
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        habito_data = HabitoBase(**{**HABITO_PRUEBA, "usuario_id": usuario.usuario_id})
        habito = crud_habito.crear_habito(db_session, habito_data)
        
        # Crear racha
        racha_data = RachaBase(habito_id=habito.habito_id)
        racha = crud_racha.crear_racha(db_session, racha_data)
        
        assert racha.habito_id == habito.habito_id
        assert racha.dias_consecutivos == 0

    def test_incrementar_racha(self, db_session, cleanup_db):
        """Test incrementar días de racha"""
        # Crear usuario, hábito y racha
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        habito_data = HabitoBase(**{**HABITO_PRUEBA, "usuario_id": usuario.usuario_id})
        habito = crud_habito.crear_habito(db_session, habito_data)
        
        racha_data = RachaBase(habito_id=habito.habito_id)
        racha = crud_racha.crear_racha(db_session, racha_data)
        
        # Incrementar
        racha_incrementada = crud_racha.incrementar_dias_racha(db_session, racha.racha_id)
        assert racha_incrementada.dias_consecutivos == 1

    def test_finalizar_racha(self, db_session, cleanup_db):
        """Test finalizar racha"""
        # Crear usuario, hábito y racha
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        habito_data = HabitoBase(**{**HABITO_PRUEBA, "usuario_id": usuario.usuario_id})
        habito = crud_habito.crear_habito(db_session, habito_data)
        
        racha_data = RachaBase(habito_id=habito.habito_id)
        racha = crud_racha.crear_racha(db_session, racha_data)
        
        # Finalizar
        racha_finalizada = crud_racha.finalizar_racha(db_session, racha.racha_id)
        assert racha_finalizada.fin_racha is not None

    def test_obtener_racha_activa(self, db_session, cleanup_db):
        """Test obtener racha activa de un hábito"""
        # Crear usuario, hábito y racha
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        habito_data = HabitoBase(**{**HABITO_PRUEBA, "usuario_id": usuario.usuario_id})
        habito = crud_habito.crear_habito(db_session, habito_data)
        
        racha_data = RachaBase(habito_id=habito.habito_id)
        racha = crud_racha.crear_racha(db_session, racha_data)
        
        # Obtener racha activa
        racha_activa = crud_racha.obtener_racha_activa_por_habito(db_session, habito.habito_id)
        assert racha_activa is not None
        assert racha_activa.racha_id == racha.racha_id


class TestCrudRecordatorio:
    """Tests para CRUD de recordatorios"""

    def test_crear_recordatorio(self, db_session, cleanup_db):
        """Test crear recordatorio mediante CRUD"""
        # Crear usuario y hábito
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        habito_data = HabitoBase(**{**HABITO_PRUEBA, "usuario_id": usuario.usuario_id})
        habito = crud_habito.crear_habito(db_session, habito_data)
        
        # Crear recordatorio
        recordatorio_data = RecordatorioBase(
            habito_id=habito.habito_id,
            mensaje_R="¡No olvides hacer ejercicio!"
        )
        recordatorio = crud_recordatorio.crear_recordatorio(db_session, recordatorio_data)
        
        assert recordatorio.habito_id == habito.habito_id
        assert recordatorio.mensaje_R == "¡No olvides hacer ejercicio!"

    def test_activar_desactivar_recordatorio(self, db_session, cleanup_db):
        """Test activar y desactivar recordatorio"""
        # Crear usuario, hábito y recordatorio
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        habito_data = HabitoBase(**{**HABITO_PRUEBA, "usuario_id": usuario.usuario_id})
        habito = crud_habito.crear_habito(db_session, habito_data)
        
        recordatorio_data = RecordatorioBase(
            habito_id=habito.habito_id,
            mensaje_R="Test"
        )
        recordatorio = crud_recordatorio.crear_recordatorio(db_session, recordatorio_data)
        
        # Desactivar
        recordatorio_desactivado = crud_recordatorio.desactivar_recordatorio(
            db_session, recordatorio.recordatorio_id
        )
        assert recordatorio_desactivado.activo_R == False
        
        # Activar
        recordatorio_activado = crud_recordatorio.activar_recordatorio(
            db_session, recordatorio.recordatorio_id
        )
        assert recordatorio_activado.activo_R == True


class TestCrudRegistroDiario:
    """Tests para CRUD de registros diarios"""

    def test_crear_registro_diario(self, db_session, cleanup_db):
        """Test crear registro diario mediante CRUD"""
        # Crear usuario y hábito
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        habito_data = HabitoBase(**{**HABITO_PRUEBA, "usuario_id": usuario.usuario_id})
        habito = crud_habito.crear_habito(db_session, habito_data)
        
        # Crear registro
        registro_data = RegistroDiarioBase(
            habito_id=habito.habito_id,
            notas_RD="Ejercicio completado"
        )
        registro = crud_registro.crear_registro_diario(db_session, registro_data)
        
        assert registro.habito_id == habito.habito_id
        assert registro.notas_RD == "Ejercicio completado"

    def test_marcar_cumplido(self, db_session, cleanup_db):
        """Test marcar registro como cumplido/no cumplido"""
        # Crear usuario, hábito y registro
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        habito_data = HabitoBase(**{**HABITO_PRUEBA, "usuario_id": usuario.usuario_id})
        habito = crud_habito.crear_habito(db_session, habito_data)
        
        registro_data = RegistroDiarioBase(habito_id=habito.habito_id)
        registro = crud_registro.crear_registro_diario(db_session, registro_data)
        
        # Marcar como cumplido
        registro_cumplido = crud_registro.marcar_como_cumplido(db_session, registro.registro_id)
        assert registro_cumplido.cumplido_RD == True
        
        # Marcar como no cumplido
        registro_no_cumplido = crud_registro.marcar_como_no_cumplido(db_session, registro.registro_id)
        assert registro_no_cumplido.cumplido_RD == False


class TestCrudUserLogro:
    """Tests para CRUD de user logros"""

    def test_crear_user_logro(self, db_session, cleanup_db):
        """Test crear user logro mediante CRUD"""
        # Crear usuario y logro
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        logro_data = LogroBase(**LOGRO_PRUEBA)
        logro = crud_logro.crear_logro(db_session, logro_data)
        
        # Crear user logro
        user_logro_data = UserLogroBase(
            usuario_id=usuario.usuario_id,
            logro_id=logro.logro_id
        )
        user_logro = crud_user_logro.crear_usuario_logro(db_session, user_logro_data)
        
        assert user_logro.usuario_id == usuario.usuario_id
        assert user_logro.logro_id == logro.logro_id

    def test_prevenir_duplicados_user_logro(self, db_session, cleanup_db):
        """Test que no se permiten duplicados de user logro"""
        # Crear usuario y logro
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        logro_data = LogroBase(**LOGRO_PRUEBA)
        logro = crud_logro.crear_logro(db_session, logro_data)
        
        # Crear primer user logro
        user_logro_data = UserLogroBase(
            usuario_id=usuario.usuario_id,
            logro_id=logro.logro_id
        )
        user_logro1 = crud_user_logro.crear_usuario_logro(db_session, user_logro_data)
        
        # Intentar crear segundo (debería devolver el existente)
        user_logro2 = crud_user_logro.crear_usuario_logro(db_session, user_logro_data)
        
        assert user_logro1.usuario_logro_id == user_logro2.usuario_logro_id

    def test_obtener_logros_por_usuario(self, db_session, cleanup_db):
        """Test obtener logros de un usuario"""
        # Crear usuario y varios logros
        usuario_data = UserCreate(**USUARIO_PRUEBA)
        usuario = crud_usuario.crear_usuario(db_session, usuario_data)
        
        for i in range(2):
            logro_data = LogroBase(
                nombre_L=f"Logro {i}",
                criterio_L=f"criterio_{i}"
            )
            logro = crud_logro.crear_logro(db_session, logro_data)
            
            user_logro_data = UserLogroBase(
                usuario_id=usuario.usuario_id,
                logro_id=logro.logro_id
            )
            crud_user_logro.crear_usuario_logro(db_session, user_logro_data)
        
        logros_usuario = crud_user_logro.obtener_logros_por_usuario(db_session, usuario.usuario_id)
        assert len(logros_usuario) == 2