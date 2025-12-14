from sqlalchemy.orm import Session
from app.models.recordatorio import Recordatorio
from app.schemas.recordatorio import RecordatorioBase
from datetime import date

def obtener_recordatorio(bd: Session, id_recordatorio: int):
    return bd.query(Recordatorio).filter(Recordatorio.recordatorio_id == id_recordatorio).first()

def obtener_recordatorios(bd: Session, saltar: int = 0, limite: int = 100):
    return bd.query(Recordatorio).offset(saltar).limit(limite).all()

def obtener_recordatorios_por_habito(bd: Session, id_habito: int):
    return bd.query(Recordatorio).filter(Recordatorio.habito_id == id_habito).all()

def obtener_recordatorios_activos(bd: Session):
    return bd.query(Recordatorio).filter(Recordatorio.activo_R == True).all()

def crear_recordatorio(bd: Session, recordatorio: RecordatorioBase):
    recordatorio_bd = Recordatorio(**recordatorio.dict())
    bd.add(recordatorio_bd)
    bd.commit()
    bd.refresh(recordatorio_bd)
    return recordatorio_bd

def actualizar_recordatorio(bd: Session, id_recordatorio: int, actualizacion_recordatorio: dict):
    recordatorio_bd = bd.query(Recordatorio).filter(Recordatorio.recordatorio_id == id_recordatorio).first()
    if not recordatorio_bd:
        return None
    
    for campo, valor in actualizacion_recordatorio.items():
        if hasattr(recordatorio_bd, campo):
            setattr(recordatorio_bd, campo, valor)
    
    bd.commit()
    bd.refresh(recordatorio_bd)
    return recordatorio_bd

def activar_recordatorio(bd: Session, id_recordatorio: int):
    recordatorio_bd = bd.query(Recordatorio).filter(Recordatorio.recordatorio_id == id_recordatorio).first()
    if recordatorio_bd:
        recordatorio_bd.activo_R = True
        bd.commit()
        bd.refresh(recordatorio_bd)
        return recordatorio_bd
    return None

def desactivar_recordatorio(bd: Session, id_recordatorio: int):
    recordatorio_bd = bd.query(Recordatorio).filter(Recordatorio.recordatorio_id == id_recordatorio).first()
    if recordatorio_bd:
        recordatorio_bd.activo_R = False
        bd.commit()
        bd.refresh(recordatorio_bd)
        return recordatorio_bd
    return None

def eliminar_recordatorio(bd: Session, id_recordatorio: int):
    recordatorio_bd = bd.query(Recordatorio).filter(Recordatorio.recordatorio_id == id_recordatorio).first()
    if recordatorio_bd:
        bd.delete(recordatorio_bd)
        bd.commit()
        return True
    return False

def marcar_envio_hoy(bd: Session, recordatorio_bd: Recordatorio):
    recordatorio_bd.fecha_ultimo_envio = date.today()
    bd.commit()
    bd.refresh(recordatorio_bd)
    return recordatorio_bd