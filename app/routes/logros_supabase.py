from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List
from supabase import Client
from app.core.supabase_client import get_supabase_client, handle_supabase_error
from app.core.security import get_current_user
from app.schemas.logro_supabase import LogroOut
from app.crud import logro_supabase as crud_logro

router = APIRouter(
    prefix="/logros",
    tags=["Logros"],
    responses={404: {"description": "No encontrado"}}
)

@router.get("/", response_model=List[LogroOut])
def listar_logros(
    saltar: int = Query(0, ge=0),
    limite: int = Query(100, gt=0, le=200),
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Lista todos los logros disponibles (público)."""
    try:
        data = crud_logro.obtener_logros(client, saltar=saltar, limite=limite)
        return data
    except Exception as e:
        handle_supabase_error(e, "listar logros")


@router.get("/tipo/{tipo}", response_model=List[LogroOut])
def obtener_logros_por_tipo(
    tipo: str,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Obtiene logros filtrados por tipo (racha, total, especial)."""
    try:
        return crud_logro.obtener_logros_por_tipo(client, tipo)
    except Exception as e:
        handle_supabase_error(e, "logros por tipo")


@router.get("/{id_logro}", response_model=LogroOut)
def obtener_logro(
    id_logro: int,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Obtiene un logro específico por ID."""
    logro = crud_logro.obtener_logro(client, id_logro)
    if not logro:
        raise HTTPException(status_code=404, detail="Logro no encontrado")
    return logro
