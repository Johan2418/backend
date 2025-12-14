"""
Tests de integración para verificar que todo el sistema funciona conjunto
"""
import pytest
from fastapi.testclient import TestClient

from test.conftest import USUARIO_PRUEBA, HABITO_PRUEBA, LOGRO_PRUEBA


class TestIntegracionSistemaCompleto:
    """Tests de integración del sistema completo"""

    def test_ciclo_completo_habitracker(self, client, setup_test_db):
        """
        Test del ciclo completo de un usuario usando HabitTracker:
        1. Registrarse
        2. Crear hábitos
        3. Crear recordatorios
        4. Registrar actividad diaria
        5. Mantener rachas
        6. Ganar logros
        """
        # 1. Crear usuario
        usuario_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        assert usuario_response.status_code == 200
        usuario_id = usuario_response.json()["usuario_id"]
        print(f"✅ Usuario creado: {usuario_id}")
        
        # 2. Crear hábito de ejercicio
        habito_ejercicio = {
            "usuario_id": usuario_id,
            "nombre_H": "Ejercicio Matutino",
            "descripcion_H": "30 minutos de ejercicio cada mañana",
            "categoria_H": "Salud",
            "objetivo_diario_H": 30
        }
        habito_response = client.post("/habitos/", json=habito_ejercicio)
        assert habito_response.status_code == 200
        habito_id = habito_response.json()["habito_id"]
        print(f"✅ Hábito creado: {habito_id}")
        
        # 3. Crear hábito de lectura
        habito_lectura = {
            "usuario_id": usuario_id,
            "nombre_H": "Lectura Diaria",
            "descripcion_H": "Leer 20 páginas cada día",
            "categoria_H": "Educación",
            "objetivo_diario_H": 20
        }
        habito2_response = client.post("/habitos/", json=habito_lectura)
        assert habito2_response.status_code == 200
        habito2_id = habito2_response.json()["habito_id"]
        
        # 4. Verificar que el usuario tiene 2 hábitos
        habitos_usuario = client.get(f"/habitos/usuario/{usuario_id}")
        assert habitos_usuario.status_code == 200
        assert len(habitos_usuario.json()) == 2
        print(f"✅ Usuario tiene {len(habitos_usuario.json())} hábitos")
        
        # 5. Crear recordatorios para los hábitos
        recordatorio_ejercicio = {
            "habito_id": habito_id,
            "mensaje_R": "🏃‍♂️ ¡Hora del ejercicio matutino! ¡Vamos!"
        }
        recordatorio_response = client.post("/recordatorios/", json=recordatorio_ejercicio)
        assert recordatorio_response.status_code == 200
        print("✅ Recordatorio de ejercicio creado")
        
        recordatorio_lectura = {
            "habito_id": habito2_id,
            "mensaje_R": "📚 ¡No olvides leer tus 20 páginas hoy!"
        }
        client.post("/recordatorios/", json=recordatorio_lectura)
        
        # 6. Crear logros del sistema
        logro_primera_semana = {
            "nombre_L": "Primera Semana",
            "descripcion_L": "Completar 7 días seguidos de un hábito",
            "criterio_L": "7_dias_consecutivos",
            "icono_L": "🏆"
        }
        logro_response = client.post("/logros/", json=logro_primera_semana)
        assert logro_response.status_code == 200
        logro_id = logro_response.json()["logro_id"]
        
        logro_constancia = {
            "nombre_L": "Constancia",
            "descripcion_L": "Completar 30 días seguidos",
            "criterio_L": "30_dias_consecutivos", 
            "icono_L": "💎"
        }
        logro2_response = client.post("/logros/", json=logro_constancia)
        logro2_id = logro2_response.json()["logro_id"]
        print(f"✅ Logros creados: {logro_id}, {logro2_id}")
        
        # 7. Simular una semana de actividad
        for dia in range(7):
            # Registrar ejercicio
            registro_ejercicio = {
                "habito_id": habito_id,
                "notas_RD": f"Día {dia + 1}: 30 minutos de ejercicio completados"
            }
            registro_response = client.post("/registros-diarios/", json=registro_ejercicio)
            assert registro_response.status_code == 200
            registro_id = registro_response.json()["registro_id"]
            
            # Marcar como cumplido
            cumplido_response = client.patch(f"/registros-diarios/{registro_id}/complete")
            assert cumplido_response.status_code == 200
            
            # Registrar lectura (solo 5 días)
            if dia < 5:
                registro_lectura = {
                    "habito_id": habito2_id,
                    "notas_RD": f"Día {dia + 1}: 20 páginas leídas"
                }
                registro2_response = client.post("/registros-diarios/", json=registro_lectura)
                registro2_id = registro2_response.json()["registro_id"]
                client.patch(f"/registros-diarios/{registro2_id}/complete")
        
        print("✅ Simulada una semana de actividad")
        
        # 8. Crear y gestionar rachas
        racha_ejercicio = {"habito_id": habito_id}
        racha_response = client.post("/rachas/", json=racha_ejercicio)
        assert racha_response.status_code == 200
        racha_id = racha_response.json()["racha_id"]
        
        # Simular incremento de racha por 7 días
        for _ in range(7):
            client.patch(f"/rachas/{racha_id}/increment")
        
        # Verificar racha
        racha_actual = client.get(f"/rachas/{racha_id}")
        assert racha_actual.status_code == 200
        assert racha_actual.json()["dias_consecutivos"] == 7
        print(f"✅ Racha de ejercicio: {racha_actual.json()['dias_consecutivos']} días")
        
        # 9. Asignar logro por completar primera semana
        user_logro = {
            "usuario_id": usuario_id,
            "logro_id": logro_id
        }
        user_logro_response = client.post("/usuario-logros/", json=user_logro)
        assert user_logro_response.status_code == 200
        print("✅ Logro 'Primera Semana' otorgado")
        
        # 10. Verificar logros del usuario
        logros_usuario = client.get(f"/usuario-logros/user/{usuario_id}")
        assert logros_usuario.status_code == 200
        assert len(logros_usuario.json()) == 1
        print(f"✅ Usuario tiene {len(logros_usuario.json())} logro(s)")
        
        # 11. Verificar estadísticas finales
        # Obtener todos los registros del usuario
        todos_registros = client.get("/registros-diarios/")
        registros_usuario = [r for r in todos_registros.json() if r["habito_id"] in [habito_id, habito2_id]]
        registros_cumplidos = [r for r in registros_usuario if r["cumplido_RD"]]
        
        print(f"✅ Estadísticas finales:")
        print(f"   - Hábitos creados: 2")
        print(f"   - Registros totales: {len(registros_usuario)}")
        print(f"   - Registros cumplidos: {len(registros_cumplidos)}")
        print(f"   - Racha más larga: 7 días")
        print(f"   - Logros obtenidos: 1")
        
        # Verificaciones finales
        assert len(registros_cumplidos) >= 10  # Al menos 7 de ejercicio + 5 de lectura
        assert racha_actual.json()["dias_consecutivos"] == 7
        assert len(logros_usuario.json()) == 1

    def test_manejo_multiples_usuarios(self, client, setup_test_db):
        """Test sistema con múltiples usuarios independientes"""
        usuarios_datos = [
            {"nombre_U": "Juan Pérez", "email_U": "juan@example.com", "contrasenia": "pass123"},
            {"nombre_U": "María García", "email_U": "maria@example.com", "contrasenia": "pass123"},
            {"nombre_U": "Carlos López", "email_U": "carlos@example.com", "contrasenia": "pass123"}
        ]
        
        usuarios_ids = []
        
        # Crear usuarios
        for usuario_data in usuarios_datos:
            response = client.post("/usuarios/", json=usuario_data)
            assert response.status_code == 200
            usuarios_ids.append(response.json()["usuario_id"])
        
        # Crear hábitos diferentes para cada usuario
        habitos_por_usuario = []
        for i, usuario_id in enumerate(usuarios_ids):
            habito_data = {
                "usuario_id": usuario_id,
                "nombre_H": f"Hábito Personalizado {i+1}",
                "descripcion_H": f"Hábito específico del usuario {i+1}",
                "objetivo_diario_H": (i+1) * 10
            }
            response = client.post("/habitos/", json=habito_data)
            assert response.status_code == 200
            habitos_por_usuario.append(response.json()["habito_id"])
        
        # Verificar que cada usuario solo ve sus hábitos
        for i, usuario_id in enumerate(usuarios_ids):
            response = client.get(f"/habitos/usuario/{usuario_id}")
            assert response.status_code == 200
            habitos = response.json()
            assert len(habitos) == 1
            assert habitos[0]["usuario_id"] == usuario_id
            assert habitos[0]["objetivo_diario_H"] == (i+1) * 10
        
        print(f"✅ {len(usuarios_ids)} usuarios con hábitos independientes")

    def test_consistencia_relaciones_bd(self, client, setup_test_db):
        """Test consistencia de relaciones en base de datos"""
        # Crear usuario
        usuario_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = usuario_response.json()["usuario_id"]
        
        # Crear hábito
        habito_data = {**HABITO_PRUEBA, "usuario_id": usuario_id}
        habito_response = client.post("/habitos/", json=habito_data)
        habito_id = habito_response.json()["habito_id"]
        
        # Crear logro
        logro_response = client.post("/logros/", json=LOGRO_PRUEBA)
        logro_id = logro_response.json()["logro_id"]
        
        # Crear registro diario
        registro_data = {"habito_id": habito_id, "notas_RD": "Test"}
        registro_response = client.post("/registros-diarios/", json=registro_data)
        registro_id = registro_response.json()["registro_id"]
        
        # Crear racha
        racha_data = {"habito_id": habito_id}
        racha_response = client.post("/rachas/", json=racha_data)
        racha_id = racha_response.json()["racha_id"]
        
        # Crear recordatorio
        recordatorio_data = {"habito_id": habito_id, "mensaje_R": "Test"}
        recordatorio_response = client.post("/recordatorios/", json=recordatorio_data)
        recordatorio_id = recordatorio_response.json()["recordatorio_id"]
        
        # Crear user_logro
        user_logro_data = {"usuario_id": usuario_id, "logro_id": logro_id}
        user_logro_response = client.post("/usuario-logros/", json=user_logro_data)
        user_logro_id = user_logro_response.json()["usuario_logro_id"]
        
        # Verificar que todas las relaciones existen y son consistentes
        print("✅ Todas las entidades creadas correctamente")
        
        # Verificar acceso a datos relacionados
        habitos_usuario = client.get(f"/habitos/usuario/{usuario_id}")
        assert len(habitos_usuario.json()) == 1
        
        registros_habito = client.get(f"/registros-diarios/habito/{habito_id}")
        assert len(registros_habito.json()) == 1
        
        rachas_habito = client.get(f"/rachas/habito/{habito_id}")
        assert len(rachas_habito.json()) == 1
        
        recordatorios_habito = client.get(f"/recordatorios/habito/{habito_id}")
        assert len(recordatorios_habito.json()) == 1
        
        logros_usuario = client.get(f"/usuario-logros/user/{usuario_id}")
        assert len(logros_usuario.json()) == 1
        
        print("✅ Todas las relaciones son consistentes")

    def test_limites_y_validaciones(self, client, setup_test_db):
        """Test límites del sistema y validaciones"""
        # Test paginación con muchos datos
        usuario_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = usuario_response.json()["usuario_id"]
        
        # Crear muchos hábitos
        for i in range(25):
            habito_data = {
                "usuario_id": usuario_id,
                "nombre_H": f"Hábito {i:02d}",
                "descripcion_H": f"Descripción del hábito número {i}",
                "objetivo_diario_H": i + 1
            }
            client.post("/habitos/", json=habito_data)
        
        # Test paginación
        response_pagina1 = client.get(f"/habitos/usuario/{usuario_id}?saltar=0&limite=10")
        response_pagina2 = client.get(f"/habitos/usuario/{usuario_id}?saltar=10&limite=10")
        response_pagina3 = client.get(f"/habitos/usuario/{usuario_id}?saltar=20&limite=10")
        
        assert len(response_pagina1.json()) == 10
        assert len(response_pagina2.json()) == 10
        assert len(response_pagina3.json()) == 5
        
        print("✅ Paginación funciona correctamente")
        
        # Test validaciones de datos
        datos_invalidos = [
            {"nombre_U": "", "email_U": "test@example.com", "contrasenia": "pass"},  # Nombre vacío
            {"nombre_U": "Test", "email_U": "email_invalido", "contrasenia": "pass"},  # Email inválido
            {"nombre_U": "Test", "email_U": "test2@example.com"},  # Sin contraseña
        ]
        
        for datos in datos_invalidos:
            response = client.post("/usuarios/", json=datos)
            assert response.status_code == 422
        
        print("✅ Validaciones funcionan correctamente")

    def test_performance_basico(self, client, setup_test_db):
        """Test básico de performance"""
        import time
        
        # Crear usuario y hábito
        usuario_response = client.post("/usuarios/", json=USUARIO_PRUEBA)
        usuario_id = usuario_response.json()["usuario_id"]
        
        habito_data = {**HABITO_PRUEBA, "usuario_id": usuario_id}
        habito_response = client.post("/habitos/", json=habito_data)
        habito_id = habito_response.json()["habito_id"]
        
        # Test performance de creación masiva de registros
        inicio = time.time()
        
        for i in range(50):
            registro_data = {
                "habito_id": habito_id,
                "notas_RD": f"Registro automático {i}"
            }
            response = client.post("/registros-diarios/", json=registro_data)
            assert response.status_code == 200
        
        tiempo_total = time.time() - inicio
        tiempo_por_operacion = tiempo_total / 50
        
        print(f"✅ Performance: {tiempo_por_operacion:.3f}s por operación")
        print(f"   Tiempo total para 50 registros: {tiempo_total:.3f}s")
        
        # Debería ser razonablemente rápido (< 100ms por operación)
        assert tiempo_por_operacion < 0.1, f"Operaciones muy lentas: {tiempo_por_operacion:.3f}s"
