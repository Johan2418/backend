from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.deps import get_db
from app.crud import racha as crud_racha
from app.schemas.racha import RachaBase, RachaResponse

router = APIRouter(
    tags=["Rachas"],
    responses={404: {"description": "No encontrado"}}
)

@router.post("/", response_model=RachaResponse)
def crear_racha(racha: RachaBase, bd: Session = Depends(get_db)):
    return crud_racha.crear_racha(bd=bd, racha=racha)

@router.get("/", response_model=List[RachaResponse])
def obtener_rachas(saltar: int = 0, limite: int = 100, bd: Session = Depends(get_db)):
    rachas = crud_racha.obtener_rachas(bd, saltar=saltar, limite=limite)
    return rachas

@router.get("/habito/{id_habito}", response_model=List[RachaResponse])
def obtener_rachas_por_habito(id_habito: int, bd: Session = Depends(get_db)):
    rachas = crud_racha.obtener_rachas_por_habito(bd, id_habito=id_habito)
    return rachas

@router.get("/habito/{id_habito}/activa", response_model=RachaResponse)
def obtener_racha_activa_por_habito(id_habito: int, bd: Session = Depends(get_db)):
    racha = crud_racha.obtener_racha_activa_por_habito(bd, id_habito=id_habito)
    if racha is None:
        raise HTTPException(status_code=404, detail="No se encontró racha activa para este hábito")
    return racha

@router.get("/{id_racha}", response_model=RachaResponse)
def obtener_racha(id_racha: int, bd: Session = Depends(get_db)):
    racha_bd = crud_racha.obtener_racha(bd, id_racha=id_racha)
    if racha_bd is None:
        raise HTTPException(status_code=404, detail="Racha no encontrada")
    return racha_bd

@router.put("/{id_racha}", response_model=RachaResponse)
def actualizar_racha(id_racha: int, actualizacion_racha: dict, bd: Session = Depends(get_db)):
    racha_bd = crud_racha.actualizar_racha(bd, id_racha=id_racha, actualizacion_racha=actualizacion_racha)
    if racha_bd is None:
        raise HTTPException(status_code=404, detail="Racha no encontrada")
    return racha_bd

@router.patch("/{id_racha}/finalizar", response_model=RachaResponse)
def finalizar_racha(id_racha: int, bd: Session = Depends(get_db)):
    racha_bd = crud_racha.finalizar_racha(bd, id_racha=id_racha)
    if racha_bd is None:
        raise HTTPException(status_code=404, detail="Racha no encontrada")
    return racha_bd

@router.patch("/{id_racha}/incrementar", response_model=RachaResponse)
def incrementar_dias_racha(id_racha: int, bd: Session = Depends(get_db)):
    racha_bd = crud_racha.incrementar_dias_racha(bd, id_racha=id_racha)
    if racha_bd is None:
        raise HTTPException(status_code=404, detail="Racha no encontrada")
    return racha_bd

@router.delete("/{id_racha}")
def eliminar_racha(id_racha: int, bd: Session = Depends(get_db)):
    exito = crud_racha.eliminar_racha(bd, id_racha=id_racha)
    if not exito:
        raise HTTPException(status_code=404, detail="Racha no encontrada")
    return {"mensaje": "Racha eliminada exitosamente"}