from pydantic import BaseModel
from datetime import datetime
from typing import List


class HabitoBase(BaseModel):
    usuario_id: int
    nombre_H: str
    descripcion_H: str | None = None
    categoria_H: str | None = None
    objetivo_diario_H: int
    hora_preferencia_H: str | None = None
    icono: str | None = None
    color: str | None = None
    # Aceptar lista de días o cadena (el CRUD normaliza a string si es lista)
    dias_repeticion: List[str] | str | None = None
    recordatorio_activo: bool = False
    momento_dia: str | None = None


class HabitoResponse(HabitoBase):
    habito_id: int
    activo_H: bool
    fecha_creacion_H: datetime
    hora_preferencia_H: str | None = None
    icono: str | None = None
    color: str | None = None
    dias_repeticion: List[str] | str | None = None
    recordatorio_activo: bool = False
    momento_dia: str | None = None

    class Config:
        from_attributes = True