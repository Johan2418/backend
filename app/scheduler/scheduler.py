from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, date
from sqlalchemy import or_
from app.core.database import SessionLocal
from app.models.recordatorio import Recordatorio
from app.models.habito import Habito
from app.models.registro_diario import RegistroDiario
from app.utils.email_sender import enviar_correo


def revisar_recordatorios():
    db = SessionLocal()
    ahora = datetime.now().time()
    hoy = date.today()

    # Buscar recordatorios activos que ya cumplieron hora y que aun no se enviaron hoy
    recordatorios = db.query(Recordatorio).filter(
        Recordatorio.hora_R <= ahora,
        Recordatorio.activo_R == True,
        or_(
            Recordatorio.fecha_ultimo_envio.is_(None),
            Recordatorio.fecha_ultimo_envio < hoy
        )
    ).all()

    for r in recordatorios:
        habito = db.query(Habito).filter(Habito.habito_id == r.habito_id).first()
        if not habito or not habito.usuario:
            continue

        usuario = habito.usuario

        registro_hoy = db.query(RegistroDiario).filter(
            RegistroDiario.habito_id == habito.habito_id,
            RegistroDiario.cumplido_RD == True,
            RegistroDiario.fecha_RD >= datetime.combine(hoy, datetime.min.time()),
            RegistroDiario.fecha_RD <= datetime.combine(hoy, datetime.max.time()),
        ).first()

        if registro_hoy:
            continue

        enviar_correo(
            usuario.email_U,
            f"Recordatorio para tu hábito '{habito.nombre_H}': {r.mensaje_R}"
        )


        r.fecha_ultimo_envio = hoy
        db.add(r)

    db.commit()
    db.close()


def iniciar_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(revisar_recordatorios, "interval", minutes=1)
    scheduler.start()
