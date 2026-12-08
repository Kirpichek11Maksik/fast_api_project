import uuid

from faststream.rabbit import RabbitBroker, RabbitQueue

from setting import Settings


class MailClient:
    QUEUE = "email_queue"

    def __init__(self, settings: Settings):
        self.settings = settings

    async def send_email_task(self, subject: str, text: str, to: str) -> None:
        await self._publish_email(
            {
                "subject": subject,
                "message": text,
                "user_email": to,
            },
        )

    async def send_welcome_email(self, to: str) -> None:
        await self._publish_email(
            {
                "subject": "Калайсындар",
                "message": "Салам алейкум",
                "user_email": to,
            },
            reply_to="callback_mail_queue",
        )

    async def _publish_email(
        self,
        email_body: dict[str, str],
        reply_to: str | None = None,
    ) -> None:
        broker = RabbitBroker(self.settings.AMQP_URL)
        try:
            await broker.start()
            await broker.declare_queue(RabbitQueue(self.QUEUE, durable=True))
            await broker.publish(
                message=email_body,
                queue=self.QUEUE,
                correlation_id=str(uuid.uuid4()),
                reply_to=reply_to,
                persist=True,
            )
        finally:
            await broker.stop()