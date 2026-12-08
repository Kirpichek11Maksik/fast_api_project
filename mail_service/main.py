from faststream import FastStream
from faststream.rabbit import RabbitBroker, RabbitMessage, RabbitQueue

from mail_service.schemas import UserMessageBody
from mail_service.service import MailService
from mail_service.settings import Settings

settings = Settings()
broker = RabbitBroker(settings.AMQP_URL)
app = FastStream(broker)
mail_service = MailService(settings=settings, broker=broker)


async def handle_email(
    email_body: UserMessageBody,
    message: RabbitMessage,
) -> None:
    await mail_service.consume_mail(
        email_body=email_body,
        correlation_id=message.correlation_id,
    )


broker.subscriber(RabbitQueue("email_queue", durable=True))(handle_email)
broker.subscriber(RabbitQueue("emai_queue", durable=True))(handle_email)
broker.subscriber(RabbitQueue("mail_queue", durable=True))(handle_email)
