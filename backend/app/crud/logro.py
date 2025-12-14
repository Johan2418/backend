from sqlalchemy.orm import Session
from app.models.logro import Logro
from app.schemas.logro import LogroBase
from app.models.user_logro import UserLogro
from datetime import date

def obtener_logro(bd: Session, id_logro: int):
    return bd.query(Logro).filter(Logro.logro_id == id_logro).first()

def obtener_logros(bd: Session, saltar: int = 0, limite: int = 100):
    return bd.query(Logro).offset(saltar).limit(limite).all()

def crear_logro(bd: Session, logro: LogroBase):
    logro_bd = Logro(**logro.dict())
    bd.add(logro_bd)
    bd.commit()
    bd.refresh(logro_bd)
    return logro_bd

def actualizar_logro(bd: Session, id_logro: int, actualizacion_logro: dict):
    logro_bd = bd.query(Logro).filter(Logro.logro_id == id_logro).first()
    if not logro_bd:
        return None
    
    for campo, valor in actualizacion_logro.items():
        if hasattr(logro_bd, campo):
            setattr(logro_bd, campo, valor)
    
    bd.commit()
    bd.refresh(logro_bd)
    return logro_bd

def eliminar_logro(bd: Session, id_logro: int):
    logro_bd = bd.query(Logro).filter(Logro.logro_id == id_logro).first()
    if logro_bd:
        bd.delete(logro_bd)
        bd.commit()
        return True
    return False

def asignar_logro(bd: Session, usuario_id: int, logro_id: int):

    existente = bd.query(UserLogro).filter(
        UserLogro.usuario_id == usuario_id,
        UserLogro.logro_id == logro_id
    ).first()

    if existente:
        return None  

    nuevo = UserLogro(
        usuario_id=usuario_id,
        logro_id=logro_id,
        fecha_obtenido=date.today()
    )

    bd.add(nuevo)
    bd.commit()
    bd.refresh(nuevo)
    return nuevo


def revisar_logros_por_racha(bd: Session, usuario_id: int, dias_consecutivos: int):


    if dias_consecutivos >= 1:
        asignar_logro(bd, usuario_id, logro_id=1)


    if dias_consecutivos >= 3:
        asignar_logro(bd, usuario_id, logro_id=2)


    if dias_consecutivos >= 7:
        asignar_logro(bd, usuario_id, logro_id=3)

    if dias_consecutivos >= 30:
        asignar_logro(bd, usuario_id, logro_id=4)