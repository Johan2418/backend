from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List
from supabase import Client
from app.core.supabase_client import get_supabase_client, handle_supabase_error
from app.core.security import get_current_user
from app.schemas.recordatorio_supabase import RecordatorioCreate, RecordatorioUpdate, RecordatorioOut
from app.crud import recordatorio_supabase as crud_recordatorio

router = APIRouter(
    prefix="/recordatorios",
    tags=["Recordatorios"],
    responses={404: {"description": "No encontrado"}}
)

@router.post("/", response_model=RecordatorioOut, status_code=201)
def crear_recordatorio(
    recordatorio: RecordatorioCreate,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Crear un recordatorio para un hábito del usuario."""
    try:
        nuevo = crud_recordatorio.crear_recordatorio(client, recordatorio)
        return nuevo
    except Exception as e:
        handle_supabase_error(e, "crear recordatorio")


@router.get("/", response_model=List[RecordatorioOut])
def listar_recordatorios(
    saltar: int = Query(0, ge=0),
    limite: int = Query(100, gt=0, le=200),
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Lista todos los recordatorios (filtrados por RLS vía habito_id)."""
    try:
        data = crud_recordatorio.obtener_recordatorios(client, saltar=saltar, limite=limite)
        return data
    except Exception as e:
        handle_supabase_error(e, "listar recordatorios")


@router.get("/activos", response_model=List[RecordatorioOut])
def obtener_recordatorios_activos(
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Lista todos los recordatorios activos del usuario."""
    try:
        data = crud_recordatorio.obtener_recordatorios_activos(client)
        return data
    except Exception as e:
        handle_supabase_error(e, "recordatorios activos")


@router.get("/habito/{habito_id}", response_model=List[RecordatorioOut])
def obtener_recordatorios_por_habito(
    habito_id: int,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Obtiene todos los recordatorios de un hábito."""
    try:
        return crud_recordatorio.obtener_recordatorios_por_habito(client, habito_id)
    except Exception as e:
        handle_supabase_error(e, "recordatorios por hábito")


@router.get("/{id_recordatorio}", response_model=RecordatorioOut)
def obtener_recordatorio(
    id_recordatorio: int,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    recordatorio = crud_recordatorio.obtener_recordatorio(client, id_recordatorio)
    if not recordatorio:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado")
    return recordatorio


@router.put("/{id_recordatorio}", response_model=RecordatorioOut)
def actualizar_recordatorio(
    id_recordatorio: int,
    cambios: RecordatorioUpdate,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Actualizar campos del recordatorio."""
    actualizado = crud_recordatorio.actualizar_recordatorio(client, id_recordatorio, cambios.dict(exclude_none=True))
    if not actualizado:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado")
    return actualizado


@router.patch("/{id_recordatorio}/activar", response_model=RecordatorioOut)
def activar_recordatorio(
    id_recordatorio: int,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Activar recordatorio."""
    recordatorio = crud_recordatorio.activar_recordatorio(client, id_recordatorio)
    if not recordatorio:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado")
    return recordatorio


@router.patch("/{id_recordatorio}/desactivar", response_model=RecordatorioOut)
def desactivar_recordatorio(
    id_recordatorio: int,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Desactivar recordatorio."""
    recordatorio = crud_recordatorio.desactivar_recordatorio(client, id_recordatorio)
    if not recordatorio:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado")
    return recordatorio


@router.delete("/{id_recordatorio}", status_code=204)
def eliminar_recordatorio(
    id_recordatorio: int,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Eliminar recordatorio."""
    exito = crud_recordatorio.eliminar_recordatorio(client, id_recordatorio)
    if not exito:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado")
    return None
