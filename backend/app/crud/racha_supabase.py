from datetime import date
from typing import List, Optional
from supabase import Client
from app.core.supabase_client import handle_supabase_error
from app.schemas.racha_supabase import RachaCreate

TABLE = "racha"

# ==============================
# Helpers
# ==============================

def _fetch_racha(client: Client, id_racha: int) -> Optional[dict]:
    resp = client.table(TABLE).select("*").eq("id", id_racha).maybe_single().execute()
    return resp.data if resp.data else None

def _fetch_racha_por_habito(client: Client, habito_id: int) -> Optional[dict]:
    """Obtiene la única racha de un hábito (constraint UNIQUE habito_id)."""
    resp = client.table(TABLE).select("*").eq("habito_id", habito_id).maybe_single().execute()
    return resp.data if resp.data else None

# ==============================
# CRUD Racha
# ==============================

def crear_racha(client: Client, racha: RachaCreate) -> dict:
    """Crea una racha (manual). Normalmente creada desde registro_diario."""
    try:
        insert_data = {
            "habito_id": racha.habito_id,
            "dias_consecutivos": racha.dias_consecutivos,
            "fecha_inicio": racha.fecha_inicio.isoformat() if racha.fecha_inicio else date.today().isoformat(),
            "fecha_fin": None,
            "activa": racha.activa
        }
        resp = client.table(TABLE).insert(insert_data).select("*").execute()
        return resp.data[0]
    except Exception as e:
        handle_supabase_error(e, "crear racha")


def obtener_racha(client: Client, id_racha: int) -> Optional[dict]:
    try:
        return _fetch_racha(client, id_racha)
    except Exception as e:
        handle_supabase_error(e, "obtener racha")


def obtener_rachas(client: Client, saltar: int = 0, limite: int = 100) -> List[dict]:
    try:
        resp = client.table(TABLE).select("*").order("created_at", desc=True).range(saltar, saltar + limite - 1).execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "listar rachas")


def obtener_racha_por_habito(client: Client, habito_id: int) -> Optional[dict]:
    """Devuelve la racha del hábito (única por habito_id)."""
    try:
        print(f"🔍 CRUD Racha: Buscando racha para habito_id: {habito_id}")
        result = _fetch_racha_por_habito(client, habito_id)
        print(f"📊 CRUD Racha: Resultado: {result}")
        return result
    except Exception as e:
        print(f"❌ CRUD Racha Error: {type(e).__name__}: {str(e)}")
        handle_supabase_error(e, "obtener racha por hábito")


def obtener_racha_activa_por_habito(client: Client, habito_id: int) -> Optional[dict]:
    """Devuelve la racha activa del hábito."""
    try:
        resp = client.table(TABLE).select("*").eq("habito_id", habito_id).eq("activa", True).maybe_single().execute()
        return resp.data if resp.data else None
    except Exception as e:
        handle_supabase_error(e, "obtener racha activa")


def actualizar_racha(client: Client, id_racha: int, cambios: dict) -> Optional[dict]:
    try:
        if not cambios:
            return obtener_racha(client, id_racha)
        resp = client.table(TABLE).update(cambios).eq("id", id_racha).select("*").execute()
        return resp.data[0] if resp.data else None
    except Exception as e:
        handle_supabase_error(e, "actualizar racha")


def incrementar_dias_racha(client: Client, id_racha: int) -> Optional[dict]:
    """Incrementa días_consecutivos en 1."""
    try:
        racha = _fetch_racha(client, id_racha)
        if not racha:
            return None
        nuevo_dias = racha.get("dias_consecutivos", 0) + 1
        return actualizar_racha(client, id_racha, {"dias_consecutivos": nuevo_dias})
    except Exception as e:
        handle_supabase_error(e, "incrementar racha")


def finalizar_racha(client: Client, id_racha: int) -> Optional[dict]:
    """Marca la racha como finalizada (activa=False, fecha_fin=hoy)."""
    try:
        cambios = {
            "activa": False,
            "fecha_fin": date.today().isoformat()
        }
        return actualizar_racha(client, id_racha, cambios)
    except Exception as e:
        handle_supabase_error(e, "finalizar racha")


def eliminar_racha(client: Client, id_racha: int) -> bool:
    try:
        prev = _fetch_racha(client, id_racha)
        if not prev:
            return False
        client.table(TABLE).delete().eq("id", id_racha).execute()
        return True
    except Exception as e:
        handle_supabase_error(e, "eliminar racha")
