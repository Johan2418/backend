from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.deps import get_db
from app.crud import user_logro as crud_user_logro
from app.schemas.user_logro import UserLogroBase, UserLogroResponse

router = APIRouter(
    tags=["Usuario Logros"],
    responses={404: {"description": "No encontrado"}}
)

@router.post("/", response_model=UserLogroResponse)
def crear_usuario_logro(usuario_logro: UserLogroBase, bd: Session = Depends(get_db)):
    return crud_user_logro.crear_usuario_logro(bd=bd, usuario_logro=usuario_logro)

@router.get("/", response_model=List[UserLogroResponse])
def obtener_usuarios_logros(saltar: int = 0, limite: int = 100, bd: Session = Depends(get_db)):
    usuarios_logros = crud_user_logro.obtener_usuarios_logros(bd, saltar=saltar, limite=limite)
    return usuarios_logros

@router.get("/user/{id_usuario}", response_model=List[UserLogroResponse])
def obtener_logros_por_usuario(id_usuario: int, bd: Session = Depends(get_db)):
    usuarios_logros = crud_user_logro.obtener_logros_por_usuario(bd, id_usuario=id_usuario)
    return usuarios_logros

@router.get("/logro/{id_logro}", response_model=List[UserLogroResponse])
def obtener_usuarios_por_logro(id_logro: int, bd: Session = Depends(get_db)):
    usuarios_logros = crud_user_logro.obtener_usuarios_por_logro(bd, id_logro=id_logro)
    return usuarios_logros

@router.get("/user/{id_usuario}/logro/{id_logro}", response_model=UserLogroResponse)
def obtener_usuario_logro_por_usuario_y_logro(id_usuario: int, id_logro: int, bd: Session = Depends(get_db)):
    usuario_logro = crud_user_logro.obtener_usuario_logro_por_usuario_y_logro(bd, id_usuario=id_usuario, id_logro=id_logro)
    if usuario_logro is None:
        raise HTTPException(status_code=404, detail="Usuario logro no encontrado")
    return usuario_logro

@router.get("/{id_usuario_logro}", response_model=UserLogroResponse)
def obtener_usuario_logro(id_usuario_logro: int, bd: Session = Depends(get_db)):
    usuario_logro_bd = crud_user_logro.obtener_usuario_logro(bd, id_usuario_logro=id_usuario_logro)
    if usuario_logro_bd is None:
        raise HTTPException(status_code=404, detail="Usuario logro no encontrado")
    return usuario_logro_bd

@router.delete("/{id_usuario_logro}")
def eliminar_usuario_logro(id_usuario_logro: int, bd: Session = Depends(get_db)):
    exito = crud_user_logro.eliminar_usuario_logro(bd, id_usuario_logro=id_usuario_logro)
    if not exito:
        raise HTTPException(status_code=404, detail="Usuario logro no encontrado")
    return {"mensaje": "Usuario logro eliminado exitosamente"}

@router.delete("/user/{id_usuario}/logro/{id_logro}")
def eliminar_usuario_logro_por_usuario_y_logro(id_usuario: int, id_logro: int, bd: Session = Depends(get_db)):
    exito = crud_user_logro.eliminar_usuario_logro_por_usuario_y_logro(bd, id_usuario=id_usuario, id_logro=id_logro)
    if not exito:
        raise HTTPException(status_code=404, detail="Usuario logro no encontrado")
    return {"mensaje": "Usuario logro eliminado exitosamente"}