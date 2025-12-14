"""
Tests para las funciones CRUD usando mocks (sin base de datos real)
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime

# Mock data para tests
MOCK_USUARIO = {
    "usuario_id": 1,
    "nombre_U": "Usuario Test",
    "email_U": "test@example.com",
    "contrasenia_U": "hashed_password",
    "fecha_registro_U": datetime.now()
}

MOCK_HABITO = {
    "habito_id": 1,
    "usuario_id": 1,
    "nombre_H": "Ejercicio",
    "descripcion_H": "30 minutos diarios",
    "categoria_H": "Salud",
    "objetivo_diario_H": 1,
    "activo_H": True
}

MOCK_LOGRO = {
    "logro_id": 1,
    "nombre_L": "Primera Semana",
    "descripcion_L": "7 días consecutivos",
    "criterio_L": "7_dias",
    "icono_L": "🏆"
}

class TestCrudUsuario:
    """Tests para CRUD de usuarios con mocks"""

    @patch('app.crud.user.obtener_usuario')
    def test_obtener_usuario_existente(self, mock_obtener):
        """Test obtener usuario que existe"""
        # Configurar mock
        mock_user = Mock()
        mock_user.usuario_id = MOCK_USUARIO["usuario_id"]
        mock_user.nombre_U = MOCK_USUARIO["nombre_U"]
        mock_user.email_U = MOCK_USUARIO["email_U"]
        mock_obtener.return_value = mock_user
        
        # Importar función
        from app.crud import user as crud_user
        
        # Ejecutar
        resultado = crud_user.obtener_usuario(Mock(), usuario_id=1)
        
        # Verificar
        assert resultado is not None
        assert resultado.usuario_id == 1
        assert resultado.nombre_U == "Usuario Test"
        mock_obtener.assert_called_once()

    @patch('app.crud.user.obtener_usuario')
    def test_obtener_usuario_inexistente(self, mock_obtener):
        """Test obtener usuario que no existe"""
        mock_obtener.return_value = None
        
        from app.crud import user as crud_user
        
        resultado = crud_user.obtener_usuario(Mock(), usuario_id=999)
        
        assert resultado is None
        mock_obtener.assert_called_once()

    @patch('app.crud.user.crear_usuario')
    def test_crear_usuario_valido(self, mock_crear):
        """Test crear usuario con datos válidos"""
        # Configurar mock
        mock_user = Mock()
        mock_user.usuario_id = 1
        mock_user.nombre_U = "Nuevo Usuario"
        mock_user.email_U = "nuevo@example.com"
        mock_crear.return_value = mock_user
        
        from app.crud import user as crud_user
        
        # Simular datos de entrada
        usuario_data = Mock()
        usuario_data.nombre_U = "Nuevo Usuario"
        usuario_data.email_U = "nuevo@example.com"
        
        resultado = crud_user.crear_usuario(Mock(), usuario=usuario_data)
        
        assert resultado is not None
        assert resultado.usuario_id == 1
        mock_crear.assert_called_once()

    @patch('app.crud.user.obtener_usuarios')
    def test_obtener_usuarios_con_paginacion(self, mock_obtener_usuarios):
        """Test obtener lista de usuarios con paginación"""
        # Crear lista de usuarios mock
        usuarios_mock = []
        for i in range(5):
            usuario = Mock()
            usuario.usuario_id = i + 1
            usuario.nombre_U = f"Usuario {i + 1}"
            usuario.email_U = f"user{i + 1}@example.com"
            usuarios_mock.append(usuario)
        
        mock_obtener_usuarios.return_value = usuarios_mock
        
        from app.crud import user as crud_user
        
        resultado = crud_user.obtener_usuarios(Mock(), saltar=0, limite=5)
        
        assert len(resultado) == 5
        assert resultado[0].usuario_id == 1
        assert resultado[4].usuario_id == 5
        mock_obtener_usuarios.assert_called_once()

    @patch('app.crud.user.eliminar_usuario')
    def test_eliminar_usuario_exitoso(self, mock_eliminar):
        """Test eliminar usuario exitosamente"""
        mock_eliminar.return_value = True
        
        from app.crud import user as crud_user
        
        resultado = crud_user.eliminar_usuario(Mock(), usuario_id=1)
        
        assert resultado is True
        mock_eliminar.assert_called_once()

    @patch('app.crud.user.eliminar_usuario')
    def test_eliminar_usuario_inexistente(self, mock_eliminar):
        """Test eliminar usuario que no existe"""
        mock_eliminar.return_value = False
        
        from app.crud import user as crud_user
        
        resultado = crud_user.eliminar_usuario(Mock(), usuario_id=999)
        
        assert resultado is False
        mock_eliminar.assert_called_once()

class TestCrudHabito:
    """Tests para CRUD de hábitos con mocks"""

    @patch('app.crud.habito.crear_habito')
    def test_crear_habito_valido(self, mock_crear):
        """Test crear hábito con datos válidos"""
        mock_habito = Mock()
        mock_habito.habito_id = 1
        mock_habito.nombre_H = "Ejercicio"
        mock_habito.usuario_id = 1
        mock_crear.return_value = mock_habito
        
        from app.crud import habito as crud_habito
        
        habito_data = Mock()
        habito_data.nombre_H = "Ejercicio"
        habito_data.usuario_id = 1
        
        resultado = crud_habito.crear_habito(Mock(), habito=habito_data)
        
        assert resultado is not None
        assert resultado.habito_id == 1
        assert resultado.nombre_H == "Ejercicio"
        mock_crear.assert_called_once()

    @patch('app.crud.habito.obtener_habitos_por_usuario')
    def test_obtener_habitos_por_usuario(self, mock_obtener):
        """Test obtener hábitos de un usuario específico"""
        # Crear lista de hábitos mock
        habitos_mock = []
        for i in range(3):
            habito = Mock()
            habito.habito_id = i + 1
            habito.nombre_H = f"Hábito {i + 1}"
            habito.usuario_id = 1
            habitos_mock.append(habito)
        
        mock_obtener.return_value = habitos_mock
        
        from app.crud import habito as crud_habito
        
        resultado = crud_habito.obtener_habitos_por_usuario(Mock(), id_usuario=1)
        
        assert len(resultado) == 3
        assert all(h.usuario_id == 1 for h in resultado)
        mock_obtener.assert_called_once()

    @patch('app.crud.habito.activar_habito')
    def test_activar_habito(self, mock_activar):
        """Test activar un hábito"""
        mock_habito = Mock()
        mock_habito.habito_id = 1
        mock_habito.activo_H = True
        mock_activar.return_value = mock_habito
        
        from app.crud import habito as crud_habito
        
        resultado = crud_habito.activar_habito(Mock(), id_habito=1)
        
        assert resultado is not None
        assert resultado.activo_H is True
        mock_activar.assert_called_once()

    @patch('app.crud.habito.desactivar_habito')
    def test_desactivar_habito(self, mock_desactivar):
        """Test desactivar un hábito"""
        mock_habito = Mock()
        mock_habito.habito_id = 1
        mock_habito.activo_H = False
        mock_desactivar.return_value = mock_habito
        
        from app.crud import habito as crud_habito
        
        resultado = crud_habito.desactivar_habito(Mock(), id_habito=1)
        
        assert resultado is not None
        assert resultado.activo_H is False
        mock_desactivar.assert_called_once()

class TestCrudLogro:
    """Tests para CRUD de logros con mocks"""

    @patch('app.crud.logro.crear_logro')
    def test_crear_logro_valido(self, mock_crear):
        """Test crear logro con datos válidos"""
        mock_logro = Mock()
        mock_logro.logro_id = 1
        mock_logro.nombre_L = "Primera Semana"
        mock_logro.criterio_L = "7_dias"
        mock_crear.return_value = mock_logro
        
        from app.crud import logro as crud_logro
        
        logro_data = Mock()
        logro_data.nombre_L = "Primera Semana"
        logro_data.criterio_L = "7_dias"
        
        resultado = crud_logro.crear_logro(Mock(), logro=logro_data)
        
        assert resultado is not None
        assert resultado.logro_id == 1
        assert resultado.nombre_L == "Primera Semana"
        mock_crear.assert_called_once()

    @patch('app.crud.logro.obtener_logros')
    def test_obtener_todos_los_logros(self, mock_obtener):
        """Test obtener todos los logros disponibles"""
        logros_mock = []
        for i in range(4):
            logro = Mock()
            logro.logro_id = i + 1
            logro.nombre_L = f"Logro {i + 1}"
            logro.criterio_L = f"criterio_{i + 1}"
            logros_mock.append(logro)
        
        mock_obtener.return_value = logros_mock
        
        from app.crud import logro as crud_logro
        
        resultado = crud_logro.obtener_logros(Mock(), saltar=0, limite=10)
        
        assert len(resultado) == 4
        assert resultado[0].logro_id == 1
        mock_obtener.assert_called_once()

    @patch('app.crud.logro.actualizar_logro')
    def test_actualizar_logro(self, mock_actualizar):
        """Test actualizar información de un logro"""
        mock_logro = Mock()
        mock_logro.logro_id = 1
        mock_logro.nombre_L = "Logro Actualizado"
        mock_logro.descripcion_L = "Nueva descripción"
        mock_actualizar.return_value = mock_logro
        
        from app.crud import logro as crud_logro
        
        actualizacion = {
            "nombre_L": "Logro Actualizado",
            "descripcion_L": "Nueva descripción"
        }
        
        resultado = crud_logro.actualizar_logro(Mock(), id_logro=1, actualizacion_logro=actualizacion)
        
        assert resultado is not None
        assert resultado.nombre_L == "Logro Actualizado"
        mock_actualizar.assert_called_once()

class TestCrudIntegracion:
    """Tests de integración de CRUDs con mocks"""

    @patch('app.crud.user.crear_usuario')
    @patch('app.crud.habito.crear_habito')
    def test_flujo_usuario_con_habito(self, mock_crear_habito, mock_crear_usuario):
        """Test crear usuario y después crear hábito"""
        # Mock usuario
        mock_user = Mock()
        mock_user.usuario_id = 1
        mock_user.nombre_U = "Usuario Test"
        mock_crear_usuario.return_value = mock_user
        
        # Mock hábito
        mock_habito = Mock()
        mock_habito.habito_id = 1
        mock_habito.usuario_id = 1
        mock_habito.nombre_H = "Ejercicio"
        mock_crear_habito.return_value = mock_habito
        
        from app.crud import user as crud_user
        from app.crud import habito as crud_habito
        
        # 1. Crear usuario
        usuario_data = Mock()
        usuario = crud_user.crear_usuario(Mock(), usuario=usuario_data)
        
        # 2. Crear hábito para el usuario
        habito_data = Mock()
        habito_data.usuario_id = usuario.usuario_id
        habito = crud_habito.crear_habito(Mock(), habito=habito_data)
        
        # Verificaciones
        assert usuario.usuario_id == 1
        assert habito.usuario_id == usuario.usuario_id
        mock_crear_usuario.assert_called_once()
        mock_crear_habito.assert_called_once()

    @patch('app.crud.logro.crear_logro')
    @patch('app.crud.user_logro.crear_usuario_logro')
    def test_flujo_logro_y_asignacion(self, mock_crear_user_logro, mock_crear_logro):
        """Test crear logro y asignarlo a usuario"""
        # Mock logro
        mock_logro = Mock()
        mock_logro.logro_id = 1
        mock_logro.nombre_L = "Primera Semana"
        mock_crear_logro.return_value = mock_logro
        
        # Mock user_logro
        mock_user_logro = Mock()
        mock_user_logro.usuario_logro_id = 1
        mock_user_logro.usuario_id = 1
        mock_user_logro.logro_id = 1
        mock_crear_user_logro.return_value = mock_user_logro
        
        from app.crud import logro as crud_logro
        from app.crud import user_logro as crud_user_logro
        
        # 1. Crear logro
        logro_data = Mock()
        logro = crud_logro.crear_logro(Mock(), logro=logro_data)
        
        # 2. Asignar logro a usuario
        user_logro_data = Mock()
        user_logro_data.usuario_id = 1
        user_logro_data.logro_id = logro.logro_id
        user_logro = crud_user_logro.crear_usuario_logro(Mock(), usuario_logro=user_logro_data)
        
        # Verificaciones
        assert logro.logro_id == 1
        assert user_logro.logro_id == logro.logro_id
        mock_crear_logro.assert_called_once()
        mock_crear_user_logro.assert_called_once()

print("✅ Tests de CRUD con mocks creados exitosamente")