from datetime import date
from typing import List, Optional
from supabase import Client
from app.core.supabase_client import handle_supabase_error
from app.schemas.registro_diario_supabase import RegistroDiarioCreate

TABLE = "registro_diario"
RACHA_TABLE = "racha"

# ==============================
# Helpers
# ==============================

def _today() -> date:
    return date.today()

def _fetch_registro(client: Client, id_registro: int) -> Optional[dict]:
    resp = client.table(TABLE).select("*").eq("id", id_registro).single().execute()
    return resp.data if resp.data else None

def _fetch_registro_por_habito_fecha(client: Client, habito_id: int, fecha: date) -> Optional[dict]:
    resp = (client.table(TABLE)
            .select("*")
            .eq("habito_id", habito_id)
            .eq("fecha", fecha.isoformat())
            .maybe_single()
            .execute())
    return resp.data if resp and resp.data else None  

def _fetch_racha(client: Client, habito_id: int) -> Optional[dict]:
    resp = client.table(RACHA_TABLE).select("*").eq("habito_id", habito_id).maybe_single().execute()
    return resp.data if resp.data else None

def _update_racha_por_completado(client: Client, habito_id: int, fecha_registro: date):
    """Actualiza la racha básica: si no existe, crear; si la última fecha es ayer, incrementar; si está rota, reiniciar.
    NOTA: Versión simplificada sin logros todavía."""
    racha = _fetch_racha(client, habito_id)
    if not racha:
        nueva = {
            "habito_id": habito_id,
            "dias_consecutivos": 1,
            "fecha_inicio": fecha_registro.isoformat(),
            "fecha_fin": None,
            "activa": True
        }
        client.table(RACHA_TABLE).insert(nueva).execute()
        return

    # Determinar última fecha en la racha
    dias = racha.get("dias_consecutivos", 0)
    fecha_inicio = racha.get("fecha_inicio")
    if not fecha_inicio or dias <= 0:
        client.table(RACHA_TABLE).update({
            "dias_consecutivos": 1,
            "fecha_inicio": fecha_registro.isoformat(),
            "fecha_fin": None,
            "activa": True
        }).eq("habito_id", habito_id).execute()
        return

    from datetime import datetime, timedelta
    inicio_dt = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
    ultima_fecha = inicio_dt + timedelta(days=dias - 1)

    ayer = fecha_registro - timedelta(days=1)

    if ultima_fecha == ayer:
        # Extender racha
        client.table(RACHA_TABLE).update({
            "dias_consecutivos": dias + 1
        }).eq("habito_id", habito_id).execute()
    elif ultima_fecha < ayer:
        # Reiniciar racha (se rompió)
        client.table(RACHA_TABLE).update({
            "dias_consecutivos": 1,
            "fecha_inicio": fecha_registro.isoformat(),
            "fecha_fin": None,
            "activa": True
        }).eq("habito_id", habito_id).execute()
    # Si ultima_fecha > ayer (inconsistencia futura), ignorar

# ==============================
# CRUD Registro Diario
# ==============================

def crear_registro_diario(client: Client, registro: RegistroDiarioCreate) -> dict:
    try:
        print(f"🔍 CRUD: Creando registro para habito_id={registro.habito_id}")
        fecha = registro.fecha or _today()
        print(f"📅 Fecha: {fecha}")
        # Evitar duplicado manual (UNIQUE ya existe pero queremos error claro)
        existente = _fetch_registro_por_habito_fecha(client, registro.habito_id, fecha)
        if existente:
            raise ValueError("Ya existe un registro para este hábito en esa fecha.")

        insert_data = {
            "habito_id": registro.habito_id,
            "fecha": fecha.isoformat(),
            "completado": registro.completado,
            "notas": registro.notas
        }
        print(f"📝 Datos a insertar: {insert_data}")
        resp = client.table(TABLE).insert(insert_data).execute()
        if not resp.data or len(resp.data) == 0:
            raise ValueError("No se pudo crear el registro en la base de datos")
        print(f"✅ Respuesta de Supabase: {resp.data}")
        nuevo = resp.data[0]

        if registro.completado:
            _update_racha_por_completado(client, registro.habito_id, fecha)
        return nuevo
    except Exception as e:
        print(f"❌ CRUD Error al crear registro: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        handle_supabase_error(e, "crear registro diario")


def obtener_registro_diario(client: Client, id_registro: int) -> Optional[dict]:
    try:
        return _fetch_registro(client, id_registro)
    except Exception as e:
        handle_supabase_error(e, "obtener registro diario")


def obtener_registros_diarios(client: Client, saltar: int = 0, limite: int = 100) -> List[dict]:
    try:
        resp = client.table(TABLE).select("*").order("fecha", desc=True).range(saltar, saltar + limite - 1).execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "listar registros diarios")


def obtener_registros_por_habito(client: Client, habito_id: int) -> List[dict]:
    try:
        resp = client.table(TABLE).select("*").eq("habito_id", habito_id).order("fecha", desc=True).execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "registros por hábito")


def actualizar_registro_diario(client: Client, id_registro: int, cambios: dict) -> Optional[dict]:
    try:
        if not cambios:
            return obtener_registro_diario(client, id_registro)
        resp = client.table(TABLE).update(cambios).eq("id", id_registro).select("*").execute()
        if not resp.data:
            return None
        actualizado = resp.data[0]
        # Si se cambió a completado True, actualizar racha
        if cambios.get("completado") is True:
            fecha_val = actualizado.get("fecha")
            if fecha_val:
                from datetime import datetime
                fecha_dt = datetime.strptime(fecha_val, "%Y-%m-%d").date()
                _update_racha_por_completado(client, actualizado["habito_id"], fecha_dt)
        return actualizado
    except Exception as e:
        handle_supabase_error(e, "actualizar registro diario")


def marcar_completado(client: Client, id_registro: int) -> Optional[dict]:
    return actualizar_registro_diario(client, id_registro, {"completado": True})


def marcar_no_completado(client: Client, id_registro: int) -> Optional[dict]:
    return actualizar_registro_diario(client, id_registro, {"completado": False})


def eliminar_registro_diario(client: Client, id_registro: int) -> bool:
    try:
        resp = client.table(TABLE).delete().eq("id", id_registro).execute()
        # Supabase delete returns [] always; confirm by prior fetch
        prev = _fetch_registro(client, id_registro)
        return prev is None
    except Exception as e:
        handle_supabase_error(e, "eliminar registro diario")
