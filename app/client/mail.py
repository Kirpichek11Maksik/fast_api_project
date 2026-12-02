from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from setting import Settings
from worker.celery import send_email_task


class MailClient:
    def __init__(self, settings: Settings):
        self.from_email = settings.FROM_EMAIL
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_password = settings.SMTP_PASSWORD

    def send_welcome_email(self, to: str) -> None:
        subject = f"Салам алейкум джигитер {to}"
        text = ""
        msg = self.__build_message(subject=subject, text=text, to=to)
        self.__send_email(msg=msg, to=to)

    def __build_message(self, subject: str, text: str, to: str) -> MIMEMultipart:
        msg = MIMEMultipart()
        msg["From"] = self.from_email
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(text, "plain"))
        return msg

    def __send_email(self, msg: MIMEMultipart, to: str):
        return send_email_task.delay(msg.as_string(), to)