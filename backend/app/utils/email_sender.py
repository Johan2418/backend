import smtplib
from email.mime.text import MIMEText

EMAIL_USER = "marlonalvime05@gmail.com"
EMAIL_PASS = "dekp uipn hpul ziqi"

def enviar_correo(destinatario, mensaje):
    msg = MIMEText(mensaje)
    msg["Subject"] = "Recordatorio de tu hábito"
    msg["From"] = EMAIL_USER
    msg["To"] = destinatario

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(EMAIL_USER, EMAIL_PASS)
        smtp.sendmail(EMAIL_USER, destinatario, msg.as_string())
