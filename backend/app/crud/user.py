from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate
from passlib.context import CryptContext

# Configurar CryptContext con truncate_error=True para evitar el bug de bcrypt
contexto_contrasenia = CryptContext(
    schemes=["bcrypt"], 
    deprecated="auto",
    bcrypt__default_rounds=12,
    bcrypt__default_ident="2b"
)

def obtener_hash_contrasenia(contrasenia: str) -> str:
    return contexto_contrasenia.hash(contrasenia)

def verificar_contrasenia(contrasenia_plana: str, contrasenia_hasheada: str) -> bool:
    return contexto_contrasenia.verify(contrasenia_plana, contrasenia_hasheada)

def obtener_usuario(bd: Session, id_usuario: int):
    return bd.query(User).filter(User.usuario_id == id_usuario).first()

def obtener_usuario_por_email(bd: Session, email: str):
    return bd.query(User).filter(User.email_U == email).first()

def obtener_usuarios(bd: Session, saltar: int = 0, limite: int = 100):
    return bd.query(User).offset(saltar).limit(limite).all()

def crear_usuario(bd: Session, usuario: UserCreate):
    contrasenia_hasheada = obtener_hash_contrasenia(usuario.contrasenia)
    usuario_bd = User(
        nombre_U=usuario.nombre_U,
        email_U=usuario.email_U,
        contrasenia_U=contrasenia_hasheada
    )
    bd.add(usuario_bd)
    bd.commit()
    bd.refresh(usuario_bd)
    return usuario_bd

def actualizar_usuario(bd: Session, id_usuario: int, actualizacion_usuario: dict):
    usuario_bd = bd.query(User).filter(User.usuario_id == id_usuario).first()
    if not usuario_bd:
        return None
    
    for campo, valor in actualizacion_usuario.items():
        if campo == "contrasenia" and valor:
            setattr(usuario_bd, "contrasenia_U", obtener_hash_contrasenia(valor))
        elif hasattr(usuario_bd, campo):
            setattr(usuario_bd, campo, valor)
    
    bd.commit()
    bd.refresh(usuario_bd)
    return usuario_bd

def eliminar_usuario(bd: Session, id_usuario: int):
    usuario_bd = bd.query(User).filter(User.usuario_id == id_usuario).first()
    if usuario_bd:
        bd.delete(usuario_bd)
        bd.commit()
        return True
    return False