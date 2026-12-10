from urllib.parse import urlencode

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 5433
    DB_USER: str = 'postgres'
    DB_PASSWORD: str = 'password'
    DB_NAME: str = 'zxcdb'
    DB_DRIVER: str = 'postgresql+asyncpg'
    CACHE_HOST: str = '127.0.0.1'
    CACHE_PORT: int = 6379
    CACHE_DB: int = 0
    AMQP_URL: str = "amqp://guest:guest@rabbitmq:5672//"
    YANDEX_CLIENT_ID: str = ""
    SMTP_HOST: str = ""
    SMTP_PORT: int = 465
    SMTP_PASSWORD: str = ""
    FROM_EMAIL: str = ""
    YANDEX_CLIENT_SECRET: str = ''
    YANDEX_REDIRECT_URI: str = "http://localhost:8000/auth/yandex"
    YANDEX_TOKEN_URL: str = 'https://oauth.yandex.com/token'

    @property
    def db_url(self):
        return f'{self.DB_DRIVER}://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}'

    @property
    def celery_redis_url(self):
        return f'redis://{self.CACHE_HOST}:{self.CACHE_PORT}/1'


    @property
    def yandex_redirect_url(self):
        if not self.YANDEX_CLIENT_ID or not self.YANDEX_CLIENT_SECRET:
            raise RuntimeError(
                "Yandex OAuth is not configured; set YANDEX_CLIENT_ID and "
                "YANDEX_CLIENT_SECRET"
            )
        params = urlencode(
            {
                "response_type": "code",
                "client_id": self.YANDEX_CLIENT_ID,
                "redirect_uri": self.YANDEX_REDIRECT_URI,
                "scope": "login:email",
            }
        )
        return f"https://oauth.yandex.com/authorize?{params}"