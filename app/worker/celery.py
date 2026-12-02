from email.mime.multipart import MIMEMultipart
import smtplib
import ssl
from setting import Settings
from celery import Celery
    

settings = Settings()

celery = Celery(__name__)
celery.conf.broker_url = settings.CELERY_REDIS_URL
celery.conf.result_backend = settings.CELERY_REDIS_URL

@celery.task(name="send_email_task")
def send_email_task(msg: str, to: str) -> None:
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, context=context) as server:
        server.login(settings.FROM_EMAIL, settings.SMTP_PASSWORD)
        server.sendmail(settings.FROM_EMAIL, to, msg)

