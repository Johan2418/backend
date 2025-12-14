"""
Tests para los routers/endpoints
"""
import pytest
from fastapi.testclient import TestClient
import json

from test.conftest import USUARIO_PRUEBA, HABITO_PRUEBA, LOGRO_PRUEBA


class TestRouterUsuarios:
    """Tests para endpoints de usuarios"""

    def test_crear_usuario_endpoint(self, client, setup_test_db):
        """Test POST /usuarios/"""
        response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        
        assert response.status_code == 200
        data = response.json()
        assert data["nombre_U"] == USUARIO_PRUEBA["nombre_U"]
        assert data["email_U"] == USUARIO_PRUEBA["email_U"]
        assert "usuario_id" in data
        assert "fecha_registro_U" in data

    def test_crear_usuario_email_duplicado(self, client, setup_test_db):
        """Test crear usuario con email duplicado"""
        # Crear primer usuario
        client.post("/usuarios/", json=USUARIO_PRUEBA)
        
        # Intentar crear segundo usuario con mismo email
        response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        
        assert response.status_code == 400
        assert "Email ya está registrado" in response.json()["detail"]

    def test_obtener_usuarios_endpoint(self, client, setup_test_db):
        """Test GET /usuarios/"""
        # Crear algunos usuarios
        for i in range(3):
            usuario_data = {
                "nombre_U": f"Usuario {i}",
                "email_U": f"user{i}@example.com",
                "contrasenia": "password123"
            }
            client.post("/usuarios/", json=usuario_data)
        
        response = client.get("/usuarios/")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    def test_obtener_usuario_por_id_endpoint(self, client, setup_test_db):
        """Test GET /usuarios/{id}"""
        # Crear usuario
        create_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = create_response.json()["usuario_id"]
        
        # Obtener usuario
        response = client.get(f"/usuarios/{usuario_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["usuario_id"] == usuario_id
        assert data["email_U"] == USUARIO_PRUEBA["email_U"]

    def test_obtener_usuario_inexistente(self, client, setup_test_db):
        """Test obtener usuario que no existe"""
        response = client.get("/usuarios/999")
        
        assert response.status_code == 404
        assert "Usuario no encontrado" in response.json()["detail"]

    def test_actualizar_usuario_endpoint(self, client, setup_test_db):
        """Test PUT /usuarios/{id}"""
        # Crear usuario
        create_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = create_response.json()["usuario_id"]
        
        # Actualizar usuario
        actualizacion = {"nombre_U": "Nombre Actualizado"}
        response = client.put(f"/usuarios/{usuario_id}", json=actualizacion)
        
        assert response.status_code == 200
        data = response.json()
        assert data["nombre_U"] == "Nombre Actualizado"

    def test_eliminar_usuario_endpoint(self, client, setup_test_db):
        """Test DELETE /usuarios/{id}"""
        # Crear usuario
        create_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = create_response.json()["usuario_id"]
        
        # Eliminar usuario
        response = client.delete(f"/usuarios/{usuario_id}")
        
        assert response.status_code == 200
        assert "exitosamente" in response.json()["mensaje"]
        
        # Verificar que ya no existe
        get_response = client.get(f"/usuarios/{usuario_id}")
        assert get_response.status_code == 404


class TestRouterHabitos:
    """Tests para endpoints de hábitos"""

    def test_crear_habito_endpoint(self, client, setup_test_db):
        """Test POST /habitos/"""
        # Crear usuario primero
        usuario_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = usuario_response.json()["usuario_id"]
        
        # Crear hábito
        habito_data = {**HABITO_PRUEBA, "usuario_id": usuario_id}
        response = client.post("/habitos/", json=habito_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["nombre_H"] == HABITO_PRUEBA["nombre_H"]
        assert data["usuario_id"] == usuario_id
        assert "habito_id" in data

    def test_obtener_habitos_por_usuario_endpoint(self, client, setup_test_db):
        """Test GET /habitos/usuario/{id}"""
        # Crear usuario
        usuario_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = usuario_response.json()["usuario_id"]
        
        # Crear varios hábitos
        for i in range(2):
            habito_data = {
                "usuario_id": usuario_id,
                "nombre_H": f"Hábito {i}",
                "descripcion_H": f"Descripción {i}",
                "objetivo_diario_H": 1
            }
            client.post("/habitos/", json=habito_data)
        
        response = client.get(f"/habitos/usuario/{usuario_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_activar_habito_endpoint(self, client, setup_test_db):
        """Test PATCH /habitos/{id}/activar"""
        # Crear usuario y hábito
        usuario_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = usuario_response.json()["usuario_id"]
        
        habito_data = {**HABITO_PRUEBA, "usuario_id": usuario_id}
        habito_response = client.post("/habitos/", json=habito_data)
        habito_id = habito_response.json()["habito_id"]
        
        # Desactivar primero
        client.patch(f"/habitos/{habito_id}/desactivar")
        
        # Activar
        response = client.patch(f"/habitos/{habito_id}/activar")
        
        assert response.status_code == 200
        data = response.json()
        assert data["activo_H"] == True

    def test_eliminar_habito_endpoint(self, client, setup_test_db):
        """Test DELETE /habitos/{id}"""
        # Crear usuario y hábito
        usuario_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = usuario_response.json()["usuario_id"]
        
        habito_data = {**HABITO_PRUEBA, "usuario_id": usuario_id}
        habito_response = client.post("/habitos/", json=habito_data)
        habito_id = habito_response.json()["habito_id"]
        
        # Eliminar
        response = client.delete(f"/habitos/{habito_id}")
        
        assert response.status_code == 200
        assert "exitosamente" in response.json()["mensaje"]


class TestRouterLogros:
    """Tests para endpoints de logros"""

    def test_crear_logro_endpoint(self, client, setup_test_db):
        """Test POST /logros/"""
        response = client.post("/logros/", json=LOGRO_PRUEBA)
        
        assert response.status_code == 200
        data = response.json()
        assert data["nombre_L"] == LOGRO_PRUEBA["nombre_L"]
        assert data["criterio_L"] == LOGRO_PRUEBA["criterio_L"]
        assert "logro_id" in data

    def test_obtener_logros_endpoint(self, client, setup_test_db):
        """Test GET /logros/"""
        # Crear varios logros
        for i in range(3):
            logro_data = {
                "nombre_L": f"Logro {i}",
                "criterio_L": f"criterio_{i}"
            }
            client.post("/logros/", json=logro_data)
        
        response = client.get("/logros/")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    def test_actualizar_logro_endpoint(self, client, setup_test_db):
        """Test PUT /logros/{id}"""
        # Crear logro
        create_response = client.post("/logros/", json=LOGRO_PRUEBA)
        logro_id = create_response.json()["logro_id"]
        
        # Actualizar
        actualizacion = {"descripcion_L": "Nueva descripción"}
        response = client.put(f"/logros/{logro_id}", json=actualizacion)
        
        assert response.status_code == 200
        data = response.json()
        assert data["descripcion_L"] == "Nueva descripción"

    def test_eliminar_logro_endpoint(self, client, setup_test_db):
        """Test DELETE /logros/{id}"""
        # Crear logro
        create_response = client.post("/logros/", json=LOGRO_PRUEBA)
        logro_id = create_response.json()["logro_id"]
        
        # Eliminar
        response = client.delete(f"/logros/{logro_id}")
        
        assert response.status_code == 200
        assert "exitosamente" in response.json()["mensaje"]


class TestIntegracionCompleta:
    """Tests de integración que prueban flujos completos"""

    def test_flujo_completo_usuario_habito_registro(self, client, setup_test_db):
        """Test flujo completo: crear usuario, hábito y registro diario"""
        # 1. Crear usuario
        usuario_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        assert usuario_response.status_code == 200
        usuario_id = usuario_response.json()["usuario_id"]
        
        # 2. Crear hábito
        habito_data = {**HABITO_PRUEBA, "usuario_id": usuario_id}
        habito_response = client.post("/habitos/", json=habito_data)
        assert habito_response.status_code == 200
        habito_id = habito_response.json()["habito_id"]
        
        # 3. Crear registro diario
        registro_data = {
            "habito_id": habito_id,
            "notas_RD": "Ejercicio completado exitosamente"
        }
        registro_response = client.post("/registros-diarios/", json=registro_data)
        assert registro_response.status_code == 200
        registro_id = registro_response.json()["registro_id"]
        
        # 4. Marcar como cumplido
        cumplido_response = client.patch(f"/registros-diarios/{registro_id}/complete")
        assert cumplido_response.status_code == 200
        assert cumplido_response.json()["cumplido_RD"] == True

    def test_flujo_usuario_logro(self, client, setup_test_db):
        """Test flujo: crear usuario, logro y asignar logro"""
        # 1. Crear usuario
        usuario_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = usuario_response.json()["usuario_id"]
        
        # 2. Crear logro
        logro_response = client.post("/logros/", json=LOGRO_PRUEBA)
        logro_id = logro_response.json()["logro_id"]
        
        # 3. Asignar logro a usuario
        user_logro_data = {
            "usuario_id": usuario_id,
            "logro_id": logro_id
        }
        user_logro_response = client.post("/usuario-logros/", json=user_logro_data)
        assert user_logro_response.status_code == 200
        
        # 4. Verificar que el usuario tiene el logro
        logros_usuario_response = client.get(f"/usuario-logros/user/{usuario_id}")
        assert logros_usuario_response.status_code == 200
        assert len(logros_usuario_response.json()) == 1

    def test_paginacion_usuarios(self, client, setup_test_db):
        """Test paginación en endpoint de usuarios"""
        # Crear muchos usuarios
        for i in range(10):
            usuario_data = {
                "nombre_U": f"Usuario {i}",
                "email_U": f"user{i}@example.com",
                "contrasenia": "password123"
            }
            client.post("/usuarios/", json=usuario_data)
        
        # Test paginación
        response = client.get("/usuarios/?saltar=5&limite=3")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    def test_validacion_datos_invalidos(self, client, setup_test_db):
        """Test validación con datos inválidos"""
        # Usuario sin email
        usuario_invalido = {
            "nombre_U": "Test User"
            # falta email_U y contrasenia
        }
        response = client.post("/usuarios/", json=usuario_invalido)
        assert response.status_code == 422
        
        # Hábito sin objetivo diario
        habito_invalido = {
            "usuario_id": 1,
            "nombre_H": "Test"
            # falta objetivo_diario_H
        }
        response = client.post("/habitos/", json=habito_invalido)
        assert response.status_code == 422


class TestErrorHandling:
    """Tests para manejo de errores"""

    def test_recurso_no_encontrado(self, client, setup_test_db):
        """Test recursos no encontrados devuelven 404"""
        response = client.get("/usuarios/999")
        assert response.status_code == 404
        
        response = client.get("/habitos/999")
        assert response.status_code == 404
        
        response = client.get("/logros/999")
        assert response.status_code == 404

    def test_metodos_no_permitidos(self, client, setup_test_db):
        """Test métodos HTTP no permitidos"""
        # PATCH en endpoint que no lo soporta
        response = client.patch("/usuarios/1")
        assert response.status_code in [405, 422]

    def test_datos_malformados(self, client, setup_test_db):
        """Test datos JSON malformados"""
        response = client.post(
            "/usuarios/", 
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
