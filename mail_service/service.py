import asyncio
import json
import smtplib
import ssl
from dataclasses import dataclass
from email.message import EmailMessage

import aio_pika

from schemas import UserMessageBody
from settings import Settings

@dataclass
class MailService:
    settings: Settings

    async def consume_mail(self, message: aio_pika.abc.AbstractIncomingMessage):
        print(message)
        async with message.process():
            email_body = UserMessageBody(**json.loads(message.body.decode()))
            correlation_id = message.correlation_id
            try:
                await self.send_email(
                    subject=email_body.subject,
                    text=email_body.message,
                    to=email_body.user_email,
                )
            except Exception as e:
                await self.send_mail_fail_callback(
                    email=email_body.user_email,
                    correlation_id=correlation_id,
                    exception=e,
                )

    async def send_mail_fail_callback(self, email: str, correlation_id: str, exception: Exception) -> None:
        from utils import get_amqp_connection

        connection = await get_amqp_connection()
        channel = await connection.channel()
        message = aio_pika.Message(
            body=f"Useremal: {email} failed with exception: {exception}".encode(),
            correlation_id=correlation_id,
        )
        await channel.default_exchange.publish(
            message=message,
            routing_key="callback_mail_queue",
        )

    async def send_email(self, subject: str, text: str, to: str) -> None:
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
        email.set_content(text)

        await asyncio.to_thread(self._send_smtp_email, email)
        print(f"Отправка письма на {to} | Тема: {subject} | Текст: {text}")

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