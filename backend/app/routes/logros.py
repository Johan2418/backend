from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.deps import get_db
from app.crud import logro as crud_logro
from app.schemas.logro import LogroBase, LogroResponse

router = APIRouter(
    tags=["Logros"],
    responses={404: {"description": "No encontrado"}}
)

@router.post("/", response_model=LogroResponse)
def crear_logro(logro: LogroBase, bd: Session = Depends(get_db)):
    return crud_logro.crear_logro(bd=bd, logro=logro)

@router.get("/", response_model=List[LogroResponse])
def obtener_logros(saltar: int = 0, limite: int = 100, bd: Session = Depends(get_db)):
    logros = crud_logro.obtener_logros(bd, saltar=saltar, limite=limite)
    return logros

@router.get("/{id_logro}", response_model=LogroResponse)
def obtener_logro(id_logro: int, bd: Session = Depends(get_db)):
    logro_bd = crud_logro.obtener_logro(bd, id_logro=id_logro)
    if logro_bd is None:
        raise HTTPException(status_code=404, detail="Logro no encontrado")
    return logro_bd

@router.put("/{id_logro}", response_model=LogroResponse)
def actualizar_logro(id_logro: int, actualizacion_logro: dict, bd: Session = Depends(get_db)):
    logro_bd = crud_logro.actualizar_logro(bd, id_logro=id_logro, actualizacion_logro=actualizacion_logro)
    if logro_bd is None:
        raise HTTPException(status_code=404, detail="Logro no encontrado")
    return logro_bd

@router.delete("/{id_logro}")
def eliminar_logro(id_logro: int, bd: Session = Depends(get_db)):
    exito = crud_logro.eliminar_logro(bd, id_logro=id_logro)
    if not exito:
        raise HTTPException(status_code=404, detail="Logro no encontrado")
    return {"mensaje": "Logro eliminado exitosamente"}