from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.registro_diario import RegistroDiario
from app.models.racha import Racha
from app.schemas.registro_diario import RegistroDiarioBase
from datetime import datetime, date, timedelta
from typing import Optional, Union
from app.crud.logro import revisar_logros_por_racha
from app.models.habito import Habito


def obtener_registros_de_hoy_por_habito(bd: Session, id_habito: int):
    hoy = date.today()
    inicio = datetime.combine(hoy, datetime.min.time())
    fin = datetime.combine(hoy, datetime.max.time())

    return bd.query(RegistroDiario).filter(
        RegistroDiario.habito_id == id_habito,
        RegistroDiario.fecha_RD >= inicio,
        RegistroDiario.fecha_RD <= fin
    ).all()


def actualizar_racha(bd: Session, id_habito: int, fecha_registro: Optional[Union[datetime, date]] = None):
    if fecha_registro is None:
        hoy = date.today()
    else:
        hoy = fecha_registro.date() if isinstance(fecha_registro, datetime) else fecha_registro

    ayer = hoy - timedelta(days=1)

    habito = bd.query(Habito).filter(Habito.habito_id == id_habito).first()
    if not habito:
        return None

    inicio_dia = datetime.combine(hoy, datetime.min.time())
    fin_dia = datetime.combine(hoy, datetime.max.time())

    registros_hoy = bd.query(RegistroDiario).filter(
        RegistroDiario.habito_id == id_habito,
        RegistroDiario.fecha_RD >= inicio_dia,
        RegistroDiario.fecha_RD <= fin_dia,
        RegistroDiario.cumplido_RD == True
    ).all()
    if len(registros_hoy) < habito.objetivo_diario_H:
        return None

    racha = bd.query(Racha).filter(
        Racha.habito_id == id_habito,
        Racha.fin_racha.is_(None)
    ).first()

    if not racha:
        nueva = Racha(
            habito_id=id_habito,
            inicio_racha=inicio_dia,
            dias_consecutivos=1
        )
        bd.add(nueva)
        bd.commit()
        bd.refresh(nueva)

        revisar_logros_por_racha(bd, habito.usuario_id, nueva.dias_consecutivos)
        return nueva

    inicio_racha_val = racha.inicio_racha
    if isinstance(inicio_racha_val, datetime):
        inicio_racha_dt = inicio_racha_val
    else:
        inicio_racha_dt = datetime.combine(inicio_racha_val, datetime.min.time())

    ultimo_dia = (inicio_racha_dt + timedelta(days=racha.dias_consecutivos - 1)).date()

    if ultimo_dia == ayer:
        racha.dias_consecutivos += 1
        bd.commit()
        bd.refresh(racha)

        revisar_logros_por_racha(bd, habito.usuario_id, racha.dias_consecutivos)
        return racha

    # Cerrar la racha anterior usando un datetime al final del día
    racha.fin_racha = datetime.combine(ultimo_dia, datetime.max.time())
    bd.commit()

    nueva = Racha(
        habito_id=id_habito,
        inicio_racha=inicio_dia,
        dias_consecutivos=1
    )
    bd.add(nueva)
    bd.commit()
    bd.refresh(nueva)

    revisar_logros_por_racha(bd, habito.usuario_id, nueva.dias_consecutivos)
    return nueva


def obtener_registro_diario(bd: Session, id_registro: int):
    return bd.query(RegistroDiario).filter(RegistroDiario.registro_id == id_registro).first()

def obtener_registros_diarios(bd: Session, saltar: int = 0, limite: int = 100):
    return bd.query(RegistroDiario).offset(saltar).limit(limite).all()

def obtener_registros_por_habito(bd: Session, id_habito: int):
    return bd.query(RegistroDiario).filter(RegistroDiario.habito_id == id_habito).all()

def obtener_registros_por_fecha(bd: Session, fecha: datetime):
    return bd.query(RegistroDiario).filter(
        RegistroDiario.fecha_RD >= fecha.replace(hour=0, minute=0, second=0),
        RegistroDiario.fecha_RD < fecha.replace(hour=23, minute=59, second=59)
    ).all()

def crear_registro_diario(bd: Session, registro: RegistroDiarioBase):
    habito = bd.query(Habito).filter(Habito.habito_id == registro.habito_id).first()

    registros_hoy = obtener_registros_de_hoy_por_habito(bd, registro.habito_id)

    if len(registros_hoy) >= habito.objetivo_diario_H:
        raise HTTPException(
            status_code=400,
            detail=f"Ya alcanzaste tu objetivo diario de {habito.objetivo_diario_H} registros."
        )
    registro_bd = RegistroDiario(**registro.dict())
    bd.add(registro_bd)
    bd.commit()
    bd.refresh(registro_bd)

    # Contar registros cumplidos en la fecha del registro (siempre usar la fecha asociada)
    fecha_reg = registro_bd.fecha_RD
    inicio = fecha_reg.replace(hour=0, minute=0, second=0, microsecond=0)
    fin = fecha_reg.replace(hour=23, minute=59, second=59, microsecond=999999)
    registros_cumplidos_en_fecha = bd.query(RegistroDiario).filter(
        RegistroDiario.habito_id == registro_bd.habito_id,
        RegistroDiario.fecha_RD >= inicio,
        RegistroDiario.fecha_RD <= fin,
        RegistroDiario.cumplido_RD == True
    ).all()

    if len(registros_cumplidos_en_fecha) == habito.objetivo_diario_H:
        actualizar_racha(bd, registro_bd.habito_id, registro_bd.fecha_RD)

    return registro_bd

def actualizar_registro_diario(bd: Session, id_registro: int, actualizacion_registro: dict):
    registro_bd = bd.query(RegistroDiario).filter(RegistroDiario.registro_id == id_registro).first()
    if not registro_bd:
        return None
    
    for campo, valor in actualizacion_registro.items():
        if hasattr(registro_bd, campo):
            setattr(registro_bd, campo, valor)
    
    bd.commit()
    bd.refresh(registro_bd)
    return registro_bd

def marcar_como_cumplido(bd: Session, id_registro: int):
    registro_bd = bd.query(RegistroDiario).filter(RegistroDiario.registro_id == id_registro).first()
    if registro_bd:
        registro_bd.cumplido_RD = True

        bd.commit()
        bd.refresh(registro_bd)

        actualizar_racha(bd, registro_bd.habito_id, registro_bd.fecha_RD)

        return registro_bd
    return None

def marcar_como_no_cumplido(bd: Session, id_registro: int):
    registro_bd = bd.query(RegistroDiario).filter(RegistroDiario.registro_id == id_registro).first()
    if registro_bd:
        registro_bd.cumplido_RD = False
        bd.commit()
        bd.refresh(registro_bd)
        return registro_bd
    return None

def eliminar_registro_diario(bd: Session, id_registro: int):
    registro_bd = bd.query(RegistroDiario).filter(RegistroDiario.registro_id == id_registro).first()
    if registro_bd:
        bd.delete(registro_bd)
        bd.commit()
        return True
    return False
