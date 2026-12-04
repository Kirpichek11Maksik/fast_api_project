import aio_pika
from settings import Settings
from service import MailService

async def get_email_service() -> MailService:
    return MailService(settings=Settings())



async def get_amqp_connection() -> aio_pika.abc.AbstractConnection:
    setting = Settings()
    return await aio_pika.connect_robust(setting.AMQP_URL)

    
async def make_aqmp_consumer():
    mail_service = await get_email_service()
    connection = await get_amqp_connection()
    channel = await connection.channel()
    queue = await channel.declare_queue("emai_queue", durable=True)
    await queue.consume(mail_service.consume_mail)