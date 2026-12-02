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
    CELERY_REDIS_URL: str = "redis://cache:6379/0"
    YANDEX_CLIENT_ID: str = '5c68f6bff1c647d79207aea2a269fcf5'
    YANDEX_CLIENT_SECRET: str = 'f6d2768b71be415ea012630174e535d7'
    YANDEX_REDIRECT_URI: str = 'http://localhost:8000/auth/yandex'
    YANDEX_TOKEN_URL: str = 'https://oauth.yandex.com/token'
    from_email: str = "zxcabaudna@gmail.com"
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 565
    SMTP_PASSWORD: str = "ndlsqhzvoxlpwjnl"

    @property
    def db_url(self):
        return f'{self.DB_DRIVER}://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}'

    @property
    def celery_redis_url(self):
        return f'redis://{self.CACHE_HOST}:{self.CACHE_PORT}/1'


    @property
    def yandex_redirect_url(self):
        return f"https://oauth.yandex.com/authorize?response_type=code&client_id={self.YANDEX_CLIENT_ID}&redirect_uri={self.YANDEX_REDIRECT_URI}"