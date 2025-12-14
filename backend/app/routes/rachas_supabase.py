from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
from supabase import Client
from app.core.supabase_client import get_supabase_admin_client, handle_supabase_error
from app.core.security import get_current_user
from app.schemas.racha_supabase import RachaCreate, RachaUpdate, RachaOut
from app.crud import racha_supabase as crud_racha

router = APIRouter(
    prefix="/rachas",
    tags=["Rachas"],
    responses={404: {"description": "No encontrado"}}
)

@router.post("/", response_model=RachaOut, status_code=201)
def crear_racha(
    racha: RachaCreate,
    current_user: dict = Depends(get_current_user)
):
    """Crear racha manualmente (normalmente auto-gestionada desde registro_diario)."""
    try:
        client = get_supabase_admin_client()
        nueva = crud_racha.crear_racha(client, racha)
        return nueva
    except Exception as e:
        handle_supabase_error(e, "crear racha")


@router.get("/", response_model=List[RachaOut])
def listar_rachas(
    saltar: int = Query(0, ge=0),
    limite: int = Query(100, gt=0, le=200),
    current_user: dict = Depends(get_current_user)
):
    """Lista todas las rachas (filtradas por RLS vía habito_id)."""
    try:
        client = get_supabase_admin_client()
        data = crud_racha.obtener_rachas(client, saltar=saltar, limite=limite)
        return data
    except Exception as e:
        handle_supabase_error(e, "listar rachas")


@router.get("/habito/{habito_id}", response_model=RachaOut)
def obtener_racha_por_habito(
    habito_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Obtiene la racha del hábito (única por constraint)."""
    try:
        print(f"🔍 Router: Obteniendo racha para habito_id={habito_id}")
        client = get_supabase_admin_client()
        print(f"✅ Router: Cliente admin obtenido")
        racha = crud_racha.obtener_racha_por_habito(client, habito_id)
        print(f"📊 Router: Racha obtenida: {racha}")
        if not racha:
            raise HTTPException(status_code=404, detail="Racha no encontrada para este hábito")
        return racha
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Router Error: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")


@router.get("/habito/{habito_id}/activa", response_model=Optional[RachaOut])
def obtener_racha_activa_por_habito(
    habito_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Devuelve la racha activa del hábito (o null si no existe/no activa)."""
    client = get_supabase_admin_client()
    racha = crud_racha.obtener_racha_activa_por_habito(client, habito_id)
    return racha  # Puede ser None


@router.get("/{id_racha}", response_model=RachaOut)
def obtener_racha(
    id_racha: int,
    current_user: dict = Depends(get_current_user)
):
    client = get_supabase_admin_client()
    racha = crud_racha.obtener_racha(client, id_racha)
    if not racha:
        raise HTTPException(status_code=404, detail="Racha no encontrada")
    return racha


@router.put("/{id_racha}", response_model=RachaOut)
def actualizar_racha(
    id_racha: int,
    cambios: RachaUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Actualizar campos de la racha."""
    client = get_supabase_admin_client()
    actualizado = crud_racha.actualizar_racha(client, id_racha, cambios.dict(exclude_none=True))
    if not actualizado:
        raise HTTPException(status_code=404, detail="Racha no encontrada")
    return actualizado


@router.patch("/{id_racha}/incrementar", response_model=RachaOut)
def incrementar_dias_racha(
    id_racha: int,
    current_user: dict = Depends(get_current_user)
):
    """Incrementa días consecutivos en 1."""
    client = get_supabase_admin_client()
    racha = crud_racha.incrementar_dias_racha(client, id_racha)
    if not racha:
        raise HTTPException(status_code=404, detail="Racha no encontrada")
    return racha


@router.patch("/{id_racha}/finalizar", response_model=RachaOut)
def finalizar_racha(
    id_racha: int,
    current_user: dict = Depends(get_current_user)
):
    """Marca la racha como finalizada (activa=False, fecha_fin=hoy)."""
    client = get_supabase_admin_client()
    racha = crud_racha.finalizar_racha(client, id_racha)
    if not racha:
        raise HTTPException(status_code=404, detail="Racha no encontrada")
    return racha


@router.delete("/{id_racha}", status_code=204)
def eliminar_racha(
    id_racha: int,
    current_user: dict = Depends(get_current_user)
):
    """Eliminar racha."""
    client = get_supabase_admin_client()
    exito = crud_racha.eliminar_racha(client, id_racha)
    if not exito:
        raise HTTPException(status_code=404, detail="Racha no encontrada")
    return None
