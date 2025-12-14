from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.deps import get_db
from app.crud import recordatorio as crud_recordatorio
from app.schemas.recordatorio import RecordatorioBase, RecordatorioResponse

router = APIRouter(
    tags=["Recordatorios"],
    responses={404: {"description": "No encontrado"}}
)

@router.post("/", response_model=RecordatorioResponse)
def crear_recordatorio(recordatorio: RecordatorioBase, bd: Session = Depends(get_db)):
    return crud_recordatorio.crear_recordatorio(bd=bd, recordatorio=recordatorio)

@router.get("/", response_model=List[RecordatorioResponse])
def obtener_recordatorios(saltar: int = 0, limite: int = 100, bd: Session = Depends(get_db)):
    recordatorios = crud_recordatorio.obtener_recordatorios(bd, saltar=saltar, limite=limite)
    return recordatorios

@router.get("/activos", response_model=List[RecordatorioResponse])
def obtener_recordatorios_activos(bd: Session = Depends(get_db)):
    recordatorios = crud_recordatorio.obtener_recordatorios_activos(bd)
    return recordatorios

@router.get("/habito/{id_habito}", response_model=List[RecordatorioResponse])
def obtener_recordatorios_por_habito(id_habito: int, bd: Session = Depends(get_db)):
    recordatorios = crud_recordatorio.obtener_recordatorios_por_habito(bd, id_habito=id_habito)
    return recordatorios

@router.get("/{id_recordatorio}", response_model=RecordatorioResponse)
def obtener_recordatorio(id_recordatorio: int, bd: Session = Depends(get_db)):
    recordatorio_bd = crud_recordatorio.obtener_recordatorio(bd, id_recordatorio=id_recordatorio)
    if recordatorio_bd is None:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado")
    return recordatorio_bd

@router.put("/{id_recordatorio}", response_model=RecordatorioResponse)
def actualizar_recordatorio(id_recordatorio: int, actualizacion_recordatorio: dict, bd: Session = Depends(get_db)):
    recordatorio_bd = crud_recordatorio.actualizar_recordatorio(bd, id_recordatorio=id_recordatorio, actualizacion_recordatorio=actualizacion_recordatorio)
    if recordatorio_bd is None:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado")
    return recordatorio_bd

@router.patch("/{id_recordatorio}/activar", response_model=RecordatorioResponse)
def activar_recordatorio(id_recordatorio: int, bd: Session = Depends(get_db)):
    recordatorio_bd = crud_recordatorio.activar_recordatorio(bd, id_recordatorio=id_recordatorio)
    if recordatorio_bd is None:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado")
    return recordatorio_bd

@router.patch("/{id_recordatorio}/desactivar", response_model=RecordatorioResponse)
def desactivar_recordatorio(id_recordatorio: int, bd: Session = Depends(get_db)):
    recordatorio_bd = crud_recordatorio.desactivar_recordatorio(bd, id_recordatorio=id_recordatorio)
    if recordatorio_bd is None:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado")
    return recordatorio_bd

@router.delete("/{id_recordatorio}")
def eliminar_recordatorio(id_recordatorio: int, bd: Session = Depends(get_db)):
    exito = crud_recordatorio.eliminar_recordatorio(bd, id_recordatorio=id_recordatorio)
    if not exito:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado")
    return {"mensaje": "Recordatorio eliminado exitosamente"}