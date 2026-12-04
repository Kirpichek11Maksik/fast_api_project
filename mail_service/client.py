import json
import uuid

import aio_pika

try:
    from mail_service.settings import Settings
except ImportError:
    from settings import Settings


class MailClient:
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