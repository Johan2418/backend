from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.deps import get_db
from app.crud import user as crud_usuario
from app.schemas.user import UserCreate, UserResponse

router = APIRouter(
    tags=["Usuarios"],
    responses={404: {"description": "No encontrado"}}
)

@router.post("/", response_model=UserResponse)
def crear_usuario(usuario: UserCreate, bd: Session = Depends(get_db)):
    usuario_bd = crud_usuario.obtener_usuario_por_email(bd, email=usuario.email_U)
    if usuario_bd:
        raise HTTPException(status_code=400, detail="Email ya está registrado")
    return crud_usuario.crear_usuario(bd=bd, usuario=usuario)

@router.get("/", response_model=List[UserResponse])
def obtener_usuarios(saltar: int = 0, limite: int = 100, bd: Session = Depends(get_db)):
    usuarios = crud_usuario.obtener_usuarios(bd, saltar=saltar, limite=limite)
    return usuarios

@router.get("/{id_usuario}", response_model=UserResponse)
def obtener_usuario(id_usuario: int, bd: Session = Depends(get_db)):
    usuario_bd = crud_usuario.obtener_usuario(bd, id_usuario=id_usuario)
    if usuario_bd is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario_bd

@router.put("/{id_usuario}", response_model=UserResponse)
def actualizar_usuario(id_usuario: int, actualizacion_usuario: dict, bd: Session = Depends(get_db)):
    usuario_bd = crud_usuario.actualizar_usuario(bd, id_usuario=id_usuario, actualizacion_usuario=actualizacion_usuario)
    if usuario_bd is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario_bd

@router.delete("/{id_usuario}")
def eliminar_usuario(id_usuario: int, bd: Session = Depends(get_db)):
    exito = crud_usuario.eliminar_usuario(bd, id_usuario=id_usuario)
    if not exito:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return {"mensaje": "Usuario eliminado exitosamente"}
