from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List
from supabase import Client
from datetime import date
from app.core.supabase_client import get_supabase_admin_client, handle_supabase_error
from app.core.security import get_current_user
from app.schemas.registro_diario_supabase import (
    RegistroDiarioCreate,
    RegistroDiarioUpdate,
    RegistroDiarioOut,
)
from app.crud import registro_diario_supabase as crud_registro

router = APIRouter(
    prefix="/registros-diarios",
    tags=["Registros Diarios"],
    responses={404: {"description": "No encontrado"}}
)

@router.post("/", response_model=RegistroDiarioOut, status_code=201)
def crear_registro_diario(
    registro: RegistroDiarioCreate,
    current_user: dict = Depends(get_current_user)
):
    """Crear un nuevo registro diario para un hábito del usuario."""
    try:
        print(f"🔍 Router: Recibido registro: {registro}")
        print(f"📝 Datos: habito_id={registro.habito_id}, fecha={registro.fecha}, completado={registro.completado}")
        client = get_supabase_admin_client()
        nuevo = crud_registro.crear_registro_diario(client, registro)
        return nuevo
    except Exception as e:
        print(f"❌ Router Error: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        handle_supabase_error(e, "crear registro diario")

@router.get("/", response_model=List[RegistroDiarioOut])
def obtener_registros_diarios(
    saltar: int = Query(0, ge=0),
    limite: int = Query(100, gt=0, le=200),
    current_user: dict = Depends(get_current_user)
):
    """Lista registros diarios (limitado) del usuario (filtrados por RLS vía hábitos)."""
    try:
        client = get_supabase_admin_client()
        data = crud_registro.obtener_registros_diarios(client, saltar=saltar, limite=limite)
        return data
    except Exception as e:
        handle_supabase_error(e, "listar registros diarios")

@router.get("/habito/{habito_id}", response_model=List[RegistroDiarioOut])
def obtener_registros_por_habito(
    habito_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Registros diarios para un hábito propio."""
    try:
        client = get_supabase_admin_client()
        return crud_registro.obtener_registros_por_habito(client, habito_id)
    except Exception as e:
        handle_supabase_error(e, "registros por hábito")

@router.get("/{id_registro}", response_model=RegistroDiarioOut)
def obtener_registro_diario(
    id_registro: int,
    current_user: dict = Depends(get_current_user)
):
    client = get_supabase_admin_client()
    registro = crud_registro.obtener_registro_diario(client, id_registro)
    if not registro:
        raise HTTPException(status_code=404, detail="Registro diario no encontrado")
    return registro

@router.put("/{id_registro}", response_model=RegistroDiarioOut)
def actualizar_registro_diario(
    id_registro: int,
    cambios: RegistroDiarioUpdate,
    current_user: dict = Depends(get_current_user)
):
    client = get_supabase_admin_client()
    actualizado = crud_registro.actualizar_registro_diario(client, id_registro, cambios.dict(exclude_none=True))
    if not actualizado:
        raise HTTPException(status_code=404, detail="Registro diario no encontrado")
    return actualizado

@router.patch("/{id_registro}/completar", response_model=RegistroDiarioOut)
def marcar_completado(
    id_registro: int,
    current_user: dict = Depends(get_current_user)
):
    client = get_supabase_admin_client()
    registro = crud_registro.marcar_completado(client, id_registro)
    if not registro:
        raise HTTPException(status_code=404, detail="Registro diario no encontrado")
    return registro

@router.patch("/{id_registro}/desmarcar", response_model=RegistroDiarioOut)
def marcar_no_completado(
    id_registro: int,
    current_user: dict = Depends(get_current_user)
):
    client = get_supabase_admin_client()
    registro = crud_registro.marcar_no_completado(client, id_registro)
    if not registro:
        raise HTTPException(status_code=404, detail="Registro diario no encontrado")
    return registro

@router.delete("/{id_registro}", status_code=204)
def eliminar_registro_diario(
    id_registro: int,
    current_user: dict = Depends(get_current_user)
):
    client = get_supabase_admin_client()
    exito = crud_registro.eliminar_registro_diario(client, id_registro)
    if not exito:
        raise HTTPException(status_code=404, detail="Registro diario no encontrado")
    return None

@router.get("/habitos/{habito_id}/calendario")
def obtener_calendario_habito(
    habito_id: int,
    year: int,
    month: int,
    current_user: dict = Depends(get_current_user)
):
    """Devuelve mapa calendario (YYYY-MM-DD -> estado) para un hábito del mes indicado."""
    from calendar import monthrange
    client = get_supabase_admin_client()
    dias_mes = monthrange(year, month)[1]
    # Obtener todos los registros del hábito (optimización futura: rango por mes)
    registros = crud_registro.obtener_registros_por_habito(client, habito_id)
    mapa = {f"{year}-{month:02d}-{dia:02d}": "sin_registro" for dia in range(1, dias_mes + 1)}
    for r in registros:
        fecha_str = r.get("fecha")
        if not fecha_str:
            continue
        try:
            from datetime import datetime
            fdt = datetime.strptime(fecha_str, "%Y-%m-%d")
        except Exception:
            continue
        if fdt.year == year and fdt.month == month:
            mapa[fecha_str] = "completo" if r.get("completado") else "incompleto"
    return mapa


@router.get("/calendario-global/{fecha}")
def registros_por_fecha_global(
    fecha: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Retorna todos los hábitos del usuario para una fecha dada con su estado de registro.
    Compatible con frontend: usa current_user del token en lugar de usuario_id en path.
    Formato de fecha: YYYY-MM-DD
    
    Respuesta:
    {
        "fecha": "2025-11-25",
        "habitos": [
            {
                "habito_id": 1,
                "nombre": "Ejercicio",
                "estado": "completo" | "incompleto" | "pendiente",
                "nota": "texto o null",
                "racha": 5
            }
        ],
        "racha": 10  // racha máxima global del usuario
    }
    """
    from datetime import datetime
    
    # Validar formato de fecha
    try:
        fecha_dt = datetime.strptime(fecha, "%Y-%m-%d").date()
    except Exception:
        raise HTTPException(status_code=400, detail="Formato inválido. Usa YYYY-MM-DD")
    
    user_id = current_user.get("id")
    client = get_supabase_admin_client()
    
    # Obtener hábitos activos del usuario
    habitos_resp = client.table("habito").select("*").eq("user_id", user_id).eq("activo", True).execute()
    habitos = habitos_resp.data or []
    
    # Filtrar hábitos que existían en la fecha consultada
    habitos_validos = [h for h in habitos if h.get("fecha_inicio") and h["fecha_inicio"] <= fecha]
    
    # Obtener registros del usuario para esa fecha específica (vía JOIN con habito)
    registros_resp = client.table("registro_diario").select("*, habito!inner(user_id)").eq("fecha", fecha).eq("habito.user_id", user_id).execute()
    registros = registros_resp.data or []
    
    # Crear mapa de registros por habito_id
    registros_map = {r["habito_id"]: r for r in registros}
    
    # Obtener rachas activas del usuario
    rachas_resp = client.table("racha").select("*, habito!inner(user_id)").eq("activa", True).eq("habito.user_id", user_id).execute()
    rachas = rachas_resp.data or []
    rachas_map = {r["habito_id"]: r for r in rachas}
    
    # Calcular racha máxima global
    racha_valor = max((r.get("dias_consecutivos", 0) for r in rachas), default=0)
    
    # Construir respuesta
    habitos_map = []
    for h in habitos_validos:
        habito_id = h["id"]
        reg = registros_map.get(habito_id)
        
        estado = "pendiente"
        nota = None
        if reg:
            estado = "completo" if reg.get("completado") else "incompleto"
            nota = reg.get("notas")
        
        racha_h = rachas_map.get(habito_id)
        racha_dias = racha_h.get("dias_consecutivos", 0) if racha_h else 0
        
        habitos_map.append({
            "habito_id": habito_id,
            "nombre": h.get("nombre"),
            "estado": estado,
            "nota": nota,
            "racha": racha_dias
        })
    
    return {
        "fecha": fecha,
        "habitos": habitos_map,
        "racha": racha_valor
    }