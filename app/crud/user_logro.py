from sqlalchemy.orm import Session
from app.models.user_logro import UserLogro
from app.schemas.user_logro import UserLogroBase

def obtener_usuario_logro(bd: Session, id_usuario_logro: int):
    return bd.query(UserLogro).filter(UserLogro.usuario_logro_id == id_usuario_logro).first()

def obtener_usuarios_logros(bd: Session, saltar: int = 0, limite: int = 100):
    return bd.query(UserLogro).offset(saltar).limit(limite).all()

def obtener_logros_por_usuario(bd: Session, id_usuario: int):
    return bd.query(UserLogro).filter(UserLogro.usuario_id == id_usuario).all()

def obtener_usuarios_por_logro(bd: Session, id_logro: int):
    return bd.query(UserLogro).filter(UserLogro.logro_id == id_logro).all()

def obtener_usuario_logro_especifico(bd: Session, id_usuario: int, id_logro: int):
    return bd.query(UserLogro).filter(
        UserLogro.usuario_id == id_usuario,
        UserLogro.logro_id == id_logro
    ).first()

def crear_usuario_logro(bd: Session, usuario_logro: UserLogroBase):
    # Verificar si ya existe el logro para este usuario
    existente = obtener_usuario_logro_especifico(bd, usuario_logro.usuario_id, usuario_logro.logro_id)
    if existente:
        return existente
    
    usuario_logro_bd = UserLogro(**usuario_logro.dict())
    bd.add(usuario_logro_bd)
    bd.commit()
    bd.refresh(usuario_logro_bd)
    return usuario_logro_bd

def eliminar_usuario_logro(bd: Session, id_usuario_logro: int):
    usuario_logro_bd = bd.query(UserLogro).filter(UserLogro.usuario_logro_id == id_usuario_logro).first()
    if usuario_logro_bd:
        bd.delete(usuario_logro_bd)
        bd.commit()
        return True
    return False

def eliminar_usuario_logro_especifico(bd: Session, id_usuario: int, id_logro: int):
    usuario_logro_bd = bd.query(UserLogro).filter(
        UserLogro.usuario_id == id_usuario,
        UserLogro.logro_id == id_logro
    ).first()
    if usuario_logro_bd:
        bd.delete(usuario_logro_bd)
        bd.commit()
        return True
    return False