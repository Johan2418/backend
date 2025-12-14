from sqlalchemy.orm import Session
from app.models.racha import Racha
from app.schemas.racha import RachaBase
from datetime import datetime

def obtener_racha(bd: Session, id_racha: int):
    return bd.query(Racha).filter(Racha.racha_id == id_racha).first()

def obtener_rachas(bd: Session, saltar: int = 0, limite: int = 100):
    return bd.query(Racha).offset(saltar).limit(limite).all()

def obtener_rachas_por_habito(bd: Session, id_habito: int):
    return bd.query(Racha).filter(Racha.habito_id == id_habito).all()

def obtener_racha_activa_por_habito(bd: Session, id_habito: int):
    return bd.query(Racha).filter(
        Racha.habito_id == id_habito,
        Racha.fin_racha.is_(None)
    ).first()

def crear_racha(bd: Session, racha: RachaBase):
    racha_bd = Racha(**racha.dict())
    bd.add(racha_bd)
    bd.commit()
    bd.refresh(racha_bd)
    return racha_bd

def actualizar_racha(bd: Session, id_racha: int, actualizacion_racha: dict):
    racha_bd = bd.query(Racha).filter(Racha.racha_id == id_racha).first()
    if not racha_bd:
        return None
    
    for campo, valor in actualizacion_racha.items():
        if hasattr(racha_bd, campo):
            setattr(racha_bd, campo, valor)
    
    bd.commit()
    bd.refresh(racha_bd)
    return racha_bd

def finalizar_racha(bd: Session, id_racha: int):
    racha_bd = bd.query(Racha).filter(Racha.racha_id == id_racha).first()
    if racha_bd:
        racha_bd.fin_racha = datetime.now()
        bd.commit()
        bd.refresh(racha_bd)
        return racha_bd
    return None

def incrementar_dias_racha(bd: Session, id_racha: int):
    racha_bd = bd.query(Racha).filter(Racha.racha_id == id_racha).first()
    if racha_bd:
        racha_bd.dias_consecutivos += 1
        bd.commit()
        bd.refresh(racha_bd)
        return racha_bd
    return None

def eliminar_racha(bd: Session, id_racha: int):
    racha_bd = bd.query(Racha).filter(Racha.racha_id == id_racha).first()
    if racha_bd:
        bd.delete(racha_bd)
        bd.commit()
        return True
    return False