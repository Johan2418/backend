from sqlalchemy.orm import Session
from app.models.habito import Habito
from app.schemas.habito import HabitoBase

def obtener_habito(bd: Session, id_habito: int):
    return bd.query(Habito).filter(Habito.habito_id == id_habito).first()

def obtener_habitos(bd: Session, saltar: int = 0, limite: int = 100):
    return bd.query(Habito).offset(saltar).limit(limite).all()

def obtener_habitos_por_usuario(bd: Session, id_usuario: int):
    return bd.query(Habito).filter(Habito.usuario_id == id_usuario).all()

def crear_habito(bd: Session, habito: HabitoBase):
    habito_data = habito.dict()
    # Normalizar dias_repeticion: permitir que el cliente envíe lista o string
    if 'dias_repeticion' in habito_data and isinstance(habito_data['dias_repeticion'], (list, tuple)):
        try:
            import json
            habito_data['dias_repeticion'] = json.dumps(habito_data['dias_repeticion'])
        except Exception:
            habito_data['dias_repeticion'] = ','.join(map(str, habito_data['dias_repeticion']))

    habito_bd = Habito(**habito_data)
    bd.add(habito_bd)
    bd.commit()
    bd.refresh(habito_bd)
    return habito_bd

def actualizar_habito(bd: Session, id_habito: int, actualizacion_habito: dict):
    habito_bd = bd.query(Habito).filter(Habito.habito_id == id_habito).first()
    if not habito_bd:
        return None
    
    # Si actualizan dias_repeticion, permitir lista
    if 'dias_repeticion' in actualizacion_habito and isinstance(actualizacion_habito['dias_repeticion'], (list, tuple)):
        try:
            import json
            actualizacion_habito['dias_repeticion'] = json.dumps(actualizacion_habito['dias_repeticion'])
        except Exception:
            actualizacion_habito['dias_repeticion'] = ','.join(map(str, actualizacion_habito['dias_repeticion']))

    for campo, valor in actualizacion_habito.items():
        if hasattr(habito_bd, campo):
            setattr(habito_bd, campo, valor)
    
    bd.commit()
    bd.refresh(habito_bd)
    return habito_bd

def eliminar_habito(bd: Session, id_habito: int):
    habito_bd = bd.query(Habito).filter(Habito.habito_id == id_habito).first()
    if habito_bd:
        bd.delete(habito_bd)
        bd.commit()
        return True
    return False

def activar_habito(bd: Session, id_habito: int):
    habito_bd = bd.query(Habito).filter(Habito.habito_id == id_habito).first()
    if habito_bd:
        habito_bd.activo_H = True
        bd.commit()
        bd.refresh(habito_bd)
        return habito_bd
    return None

def desactivar_habito(bd: Session, id_habito: int):
    habito_bd = bd.query(Habito).filter(Habito.habito_id == id_habito).first()
    if habito_bd:
        habito_bd.activo_H = False
        bd.commit()
        bd.refresh(habito_bd)
        return habito_bd
    return None