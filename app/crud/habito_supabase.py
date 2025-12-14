"""
CRUD operations for Habitos with Supabase
Refactored from SQLAlchemy to Supabase client
"""
from supabase import Client
from typing import List, Optional, Dict, Any
from app.schemas.habito_supabase import HabitoCreate
from app.core.supabase_client import handle_supabase_error
import json


def obtener_habito(client: Client, id_habito: int) -> Optional[Dict[str, Any]]:
    """Obtiene un hábito por su ID (SERIAL/INTEGER)"""
    try:
        response = client.table("habito").select("*").eq("id", id_habito).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        handle_supabase_error(e, "obtener hábito")


def obtener_habitos(
    client: Client,
    saltar: int = 0,
    limite: int = 100
) -> List[Dict[str, Any]]:
    """Obtiene lista de hábitos con paginación"""
    try:
        response = (
            client.table("habito")
            .select("*")
            .range(saltar, saltar + limite - 1)
            .execute()
        )
        return response.data
    except Exception as e:
        handle_supabase_error(e, "obtener hábitos")


def obtener_habitos_por_usuario(
    client: Client,
    id_usuario: str
) -> List[Dict[str, Any]]:
    """Obtiene todos los hábitos de un usuario específico"""
    try:
        print(f"🔍 CRUD: Buscando hábitos para user_id: {id_usuario}")
        response = (
            client.table("habito")
            .select("*")
            .eq("user_id", id_usuario)
            .order("created_at", desc=True)
            .execute()
        )
        print(f"📊 CRUD: Respuesta de Supabase - {len(response.data)} hábitos")
        if response.data:
            print(f"🔍 Primer hábito user_id: {response.data[0].get('user_id')}")
        return response.data
    except Exception as e:
        print(f"❌ CRUD Error: {e}")
        handle_supabase_error(e, "obtener hábitos por usuario")


def obtener_habitos_activos_por_usuario(
    client: Client,
    id_usuario: str
) -> List[Dict[str, Any]]:
    """Obtiene solo los hábitos activos de un usuario"""
    try:
        response = (
            client.table("habitos")
            .select("*")
            .eq("user_id", id_usuario)
            .eq("activo", True)
            .order("created_at", desc=True)
            .execute()
        )
        return response.data
    except Exception as e:
        handle_supabase_error(e, "obtener hábitos activos")


def crear_habito(client: Client, habito: HabitoCreate, user_id: str) -> Dict[str, Any]:
    """Crea un nuevo hábito y su racha inicial automáticamente"""
    try:
        from datetime import date

        habito_data = habito.dict(exclude_unset=True)
        habito_data["user_id"] = user_id

        # Ajustar nombres a columnas reales
        mapped = {
            "user_id": user_id,
            "nombre": habito_data.get("nombre"),
            "descripcion": habito_data.get("descripcion"),
            "frecuencia": habito_data.get("frecuencia"),
            "objetivo_dias": habito_data.get("objetivo_dias"),
            "color": habito_data.get("color"),
            "icono": habito_data.get("icono"),
        }

        # 1. Crear el hábito
        response = client.table("habito").insert(mapped).execute()
        nuevo_habito = response.data[0]
        habito_id = nuevo_habito["id"]

        print(f"✅ Hábito creado con ID: {habito_id}")

        # 2. Crear racha inicial automáticamente
        racha_creada = None
        try:
            racha_data = {
                "habito_id": habito_id,
                "dias_consecutivos": 0,
                "fecha_inicio": date.today().isoformat(),
                "fecha_fin": None,
                "activa": True
            }
            racha_response = client.table("racha").insert(racha_data).execute()
            if racha_response.data and len(racha_response.data) > 0:
                racha_creada = racha_response.data[0]
                print(f"✅ Racha inicial creada para hábito {habito_id}: {racha_creada}")
            else:
                print(f"⚠️ Warning: La respuesta de creación de racha está vacía para hábito {habito_id}")
        except Exception as racha_error:
            print(f"⚠️ Error: No se pudo crear racha inicial para hábito {habito_id}: {racha_error}")
            racha_creada = None

        # Retornar ambos objetos para trazabilidad
        return {"habito": nuevo_habito, "racha": racha_creada}
    except Exception as e:
        handle_supabase_error(e, "crear hábito")


def actualizar_habito(
    client: Client,
    id_habito: int,
    actualizacion_habito: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """Actualiza un hábito existente"""
    try:
        # Remover campos que no deben actualizarse
        campos_prohibidos = ["id", "user_id", "created_at"]
        datos_limpios = {
            k: v for k, v in actualizacion_habito.items()
            if k not in campos_prohibidos and v is not None
        }
        
        if not datos_limpios:
            return obtener_habito(client, id_habito)
        
        response = (
            client.table("habito")
            .update(datos_limpios)
            .eq("id", id_habito)
            .execute()
        )
        
        return response.data[0] if response.data else None
    except Exception as e:
        handle_supabase_error(e, "actualizar hábito")


def eliminar_habito(client: Client, id_habito: int) -> bool:
    """Elimina un hábito (CASCADE eliminará registros, rachas y recordatorios)"""
    try:
        response = client.table("habito").delete().eq("id", id_habito).execute()
        return len(response.data) > 0
    except Exception as e:
        handle_supabase_error(e, "eliminar hábito")


def activar_habito(client: Client, id_habito: int) -> Optional[Dict[str, Any]]:
    """Activa un hábito"""
    try:
        response = (
            client.table("habito")
            .update({"activo": True})
            .eq("id", id_habito)
            .execute()
        )
        return response.data[0] if response.data else None
    except Exception as e:
        handle_supabase_error(e, "activar hábito")


def desactivar_habito(client: Client, id_habito: int) -> Optional[Dict[str, Any]]:
    """Desactiva un hábito"""
    try:
        response = (
            client.table("habito")
            .update({"activo": False})
            .eq("id", id_habito)
            .execute()
        )
        return response.data[0] if response.data else None
    except Exception as e:
        handle_supabase_error(e, "desactivar hábito")


def obtener_habitos_por_categoria(
    client: Client,
    id_usuario: str,
    categoria: str
) -> List[Dict[str, Any]]:
    """Obtiene hábitos filtrados por categoría"""
    try:
        response = (
            client.table("habitos")
            .select("*")
            .eq("user_id", id_usuario)
            .eq("categoria", categoria)
            .execute()
        )
        return response.data
    except Exception as e:
        handle_supabase_error(e, "obtener hábitos por categoría")


def obtener_habitos_por_tipo(
    client: Client,
    id_usuario: str,
    tipo: str
) -> List[Dict[str, Any]]:
    """Obtiene hábitos filtrados por tipo (diario, semanal, mensual)"""
    try:
        response = (
            client.table("habitos")
            .select("*")
            .eq("user_id", id_usuario)
            .eq("tipo", tipo)
            .execute()
        )
        return response.data
    except Exception as e:
        handle_supabase_error(e, "obtener hábitos por tipo")
