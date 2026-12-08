from fastapi import APIRouter, Depends
from depency import get_request_user_id
from client.mail import MailClient
from setting import Settings

router = APIRouter(prefix="/message", tags=["message"])


@router.post("/message_email/")
async def create_message(
    to: str = "test@example.com",
    text: str = "Салам алейкум",
    subject: str = "Добро пожаловать",
    user_id: int = Depends(get_request_user_id),
    
):
    settings = Settings()
    client = MailClient(settings)
    await client.send_email_task(
        subject=subject,
        text=text,
        to=to,
        
    )
    return {"status": "ok"}