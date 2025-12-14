from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List
from supabase import Client
from app.core.supabase_client import get_supabase_admin_client, handle_supabase_error
from app.core.security import get_current_user
from app.schemas.habito_supabase import HabitoCreate, HabitoUpdate, HabitoOut
from app.crud import habito_supabase as crud_habito

router = APIRouter(
    prefix="/habitos",
    tags=["Hábitos"],
    responses={404: {"description": "No encontrado"}}
)

@router.post("/", response_model=HabitoOut, status_code=201)
def crear_habito(habito: HabitoCreate,
                 current_user: dict = Depends(get_current_user)):
    """Crear un nuevo hábito para el usuario autenticado"""
    try:
        client = get_supabase_admin_client()
        nuevo = crud_habito.crear_habito(client, habito, user_id=current_user["id"])
        return nuevo
    except Exception as e:
        handle_supabase_error(e, "crear hábito")

@router.get("/", response_model=List[HabitoOut])
def listar_habitos(saltar: int = Query(0, ge=0),
                   limite: int = Query(100, gt=0, le=200),
                   current_user: dict = Depends(get_current_user)):
    """Lista los hábitos del usuario autenticado (paginados)"""
    try:
        print(f"🔍 Usuario autenticado: {current_user.get('id')}")
        client = get_supabase_admin_client()
        data = crud_habito.obtener_habitos_por_usuario(client, id_usuario=current_user["id"])
        print(f"📊 Hábitos encontrados en BD: {len(data)}")
        return data[saltar:saltar+limite]
    except Exception as e:
        print(f"❌ Error al listar hábitos: {e}")
        handle_supabase_error(e, "listar hábitos")

@router.get("/{id_habito}", response_model=HabitoOut)
def obtener_habito(id_habito: int,
                   current_user: dict = Depends(get_current_user)):
    """Obtiene un hábito por ID (debe pertenecer al usuario)"""
    client = get_supabase_admin_client()
    habito = crud_habito.obtener_habito(client, id_habito)
    if not habito or habito.get("user_id") != current_user["id"]:
        raise HTTPException(status_code=404, detail="Hábito no encontrado")
    return habito

@router.put("/{id_habito}", response_model=HabitoOut)
def actualizar_habito(id_habito: int,
                      actualizacion: HabitoUpdate,
                      current_user: dict = Depends(get_current_user)):
    """Actualiza campos editables de un hábito propio"""
    client = get_supabase_admin_client()
    habito = crud_habito.obtener_habito(client, id_habito)
    if not habito or habito.get("user_id") != current_user["id"]:
        raise HTTPException(status_code=404, detail="Hábito no encontrado")
    actualizado = crud_habito.actualizar_habito(client, id_habito, actualizacion.dict(exclude_none=True))
    return actualizado

@router.patch("/{id_habito}/activar", response_model=HabitoOut)
def activar_habito(id_habito: int,
                   current_user: dict = Depends(get_current_user)):
    client = get_supabase_admin_client()
    habito = crud_habito.obtener_habito(client, id_habito)
    if not habito or habito.get("user_id") != current_user["id"]:
        raise HTTPException(status_code=404, detail="Hábito no encontrado")
    return crud_habito.activar_habito(client, id_habito)

@router.patch("/{id_habito}/desactivar", response_model=HabitoOut)
def desactivar_habito(id_habito: int,
                      current_user: dict = Depends(get_current_user)):
    client = get_supabase_admin_client()
    habito = crud_habito.obtener_habito(client, id_habito)
    if not habito or habito.get("user_id") != current_user["id"]:
        raise HTTPException(status_code=404, detail="Hábito no encontrado")
    return crud_habito.desactivar_habito(client, id_habito)

@router.delete("/{id_habito}", status_code=204)
def eliminar_habito(id_habito: int,
                    current_user: dict = Depends(get_current_user)):
    client = get_supabase_admin_client()
    habito = crud_habito.obtener_habito(client, id_habito)
    if not habito or habito.get("user_id") != current_user["id"]:
        raise HTTPException(status_code=404, detail="Hábito no encontrado")
    exito = crud_habito.eliminar_habito(client, id_habito)
    if not exito:
        raise HTTPException(status_code=404, detail="Hábito no encontrado")
    return None

