from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List
from supabase import Client
from app.core.supabase_client import get_supabase_client, handle_supabase_error
from app.core.security import get_current_user
from app.schemas.user_logro_supabase import UserLogroCreate, UserLogroOut
from app.crud import user_logro_supabase as crud_user_logro

router = APIRouter(
    prefix="/user-logros",
    tags=["Usuario Logros"],
    responses={404: {"description": "No encontrado"}}
)

@router.post("/", response_model=UserLogroOut, status_code=201)
def crear_user_logro(
    user_logro: UserLogroCreate,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Asigna un logro al usuario autenticado."""
    try:
        nuevo = crud_user_logro.crear_user_logro(client, user_logro, user_id=current_user["id"])
        return nuevo
    except Exception as e:
        handle_supabase_error(e, "crear user_logro")


@router.get("/", response_model=List[UserLogroOut])
def listar_user_logros(
    saltar: int = Query(0, ge=0),
    limite: int = Query(100, gt=0, le=200),
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Lista user_logros (filtrados por RLS)."""
    try:
        data = crud_user_logro.obtener_user_logros(client, saltar=saltar, limite=limite)
        return data
    except Exception as e:
        handle_supabase_error(e, "listar user_logros")


@router.get("/mis-logros", response_model=List[UserLogroOut])
def obtener_mis_logros(
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Obtiene todos los logros del usuario autenticado."""
    try:
        return crud_user_logro.obtener_logros_por_usuario(client, user_id=current_user["id"])
    except Exception as e:
        handle_supabase_error(e, "mis logros")


@router.get("/logro/{logro_id}/usuarios", response_model=List[UserLogroOut])
def obtener_usuarios_con_logro(
    logro_id: int,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Obtiene todos los usuarios que tienen este logro."""
    try:
        return crud_user_logro.obtener_usuarios_por_logro(client, logro_id)
    except Exception as e:
        handle_supabase_error(e, "usuarios por logro")


@router.get("/{id_user_logro}", response_model=UserLogroOut)
def obtener_user_logro(
    id_user_logro: int,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    user_logro = crud_user_logro.obtener_user_logro(client, id_user_logro)
    if not user_logro:
        raise HTTPException(status_code=404, detail="User logro no encontrado")
    return user_logro


@router.delete("/{id_user_logro}", status_code=204)
def eliminar_user_logro(
    id_user_logro: int,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Eliminar un logro obtenido."""
    exito = crud_user_logro.eliminar_user_logro(client, id_user_logro)
    if not exito:
        raise HTTPException(status_code=404, detail="User logro no encontrado")
    return None


@router.delete("/logro/{logro_id}", status_code=204)
def eliminar_mi_logro(
    logro_id: int,
    client: Client = Depends(get_supabase_client),
    current_user: dict = Depends(get_current_user)
):
    """Eliminar un logro específico del usuario autenticado."""
    exito = crud_user_logro.eliminar_user_logro_especifico(client, user_id=current_user["id"], logro_id=logro_id)
    if not exito:
        raise HTTPException(status_code=404, detail="No tienes este logro")
    return None
