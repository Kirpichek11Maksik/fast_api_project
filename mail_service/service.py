import asyncio
import smtplib
import ssl
from dataclasses import dataclass
from email.message import EmailMessage
from faststream.rabbit import RabbitBroker, RabbitQueue
from mail_service.schemas import UserMessageBody
from mail_service.settings import Settings


@dataclass
class MailService:
    settings: Settings
    broker: RabbitBroker

    async def consume_mail(
        self,
        email_body: UserMessageBody,
        correlation_id: str,
    ) -> None:
        try:
            await self.send_email(
                subject=email_body.subject,
                code=email_body.code,
                to=email_body.user_email,
            )
        except Exception as exception:
            logger.exception("Failed to send login-code email")
            await self.send_mail_fail_callback(
                email=email_body.user_email,
                correlation_id=correlation_id,
                exception=exception,
            )

    async def send_mail_fail_callback(self, email: str, correlation_id: str, exception: Exception) -> None:
        await self.broker.declare_queue(
            RabbitQueue("callback_mail_queue", durable=True),
        )
        await self.broker.publish(
            message=f"User email: {email} failed with exception: {exception}",
            queue="callback_mail_queue",
            correlation_id=correlation_id,
            persist=True,
        )

    async def send_email(self, subject: str, code: str, to: str) -> None:
        if not self.settings.SMTP_HOST:
            raise RuntimeError("SMTP_HOST is not configured")
        if not self.settings.from_email:
            raise RuntimeError("FROM_EMAIL is not configured")
        if not self.settings.SMTP_PASSWORD:
            raise RuntimeError("SMTP_PASSWORD is not configured")

        email = EmailMessage()
        email["Subject"] = subject
        email["From"] = self.settings.from_email
        email["To"] = to
        email.set_content(code)

        await asyncio.to_thread(self._send_smtp_email, email)
        print(f"Отправка письма на {to} | Тема: {subject}")

    def _send_smtp_email(self, email: EmailMessage) -> None:
        context = ssl.create_default_context()
        if self.settings.SMTP_PORT == 465:
            with smtplib.SMTP_SSL(
                self.settings.SMTP_HOST,
                self.settings.SMTP_PORT,
                context=context,
                timeout=30,
            ) as server:
                server.login(self.settings.from_email, self.settings.SMTP_PASSWORD)
                server.send_message(email)
            return

        with smtplib.SMTP(
            self.settings.SMTP_HOST,
            self.settings.SMTP_PORT,
            timeout=30,
        ) as server:
            server.starttls(context=context)
            server.login(self.settings.from_email, self.settings.SMTP_PASSWORD)
            server.send_message(email)