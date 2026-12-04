import json
import uuid

import aio_pika

from setting import Settings


class MailClient:
    QUEUE = "email_queue"

    def __init__(self, settings: Settings):
        self.settings = settings

    async def send_email_task(self, subject: str, text: str, to: str) -> None:
        email_body = {
            "subject": subject,
            "message": text,
            "user_email": to,
        }
        connection = await aio_pika.connect_robust(self.settings.AMQP_URL)
        async with connection:
            channel = await connection.channel()
            await channel.declare_queue("emai_queue", durable=True)
            message = aio_pika.Message(
                body=json.dumps(email_body).encode(),
                correlation_id=str(uuid.uuid4()),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            )
            await channel.default_exchange.publish(
                message,
                routing_key="emai_queue",
            )

    async def send_welcome_email(self, to: str) -> None:
        email_body = {
            "subject": "Калайсындар",
            "message": "Салам алейкум",
            "user_email": to,
        }
        connection = await aio_pika.connect_robust(self.settings.AMQP_URL)
        async with connection:
            channel = await connection.channel()
            message = aio_pika.Message(
                body=json.dumps(email_body).encode(),
                correlation_id=str(uuid.uuid4()),
                reply_to="callback_mail_queue"

            )
            await channel.default_exchange.publish(message=message, routing_key="mail_queue")