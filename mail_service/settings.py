from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).with_name(".local.env")),
        extra="ignore",
    )

    SMTP_HOST: str = ""
    SMTP_PORT: int = 465
    SMTP_PASSWORD: str = ""
    from_email: str = ""
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672/"
    AMQP_URL: str = "amqp://guest:guest@localhost:5672/"