from schema.auth import YandexUserData
import requests

from setting import Settings


class YandexClient:
    def __init__(self):
        self.settings = Settings()

    def get_user_info(self, code: str):
        access_token = self._get_user_access_token(code=code)
        user_info = requests.get(
            "https://login.yandex.ru/info?format=json",
            headers={"Authorization": f"OAuth {access_token}"},
            timeout=15,
        )
        user_info.raise_for_status()
        return YandexUserData(**user_info.json(), access_token=access_token)

    def _get_user_access_token(self, code: str) -> str:
        data = {
            "code": code,
            "client_id": self.settings.YANDEX_CLIENT_ID,
            "client_secret": self.settings.YANDEX_CLIENT_SECRET,
            "grant_type": "authorization_code",
        }
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
        }
        response = requests.post(
            self.settings.YANDEX_TOKEN_URL,
            data=data,
            headers=headers,
            timeout=15,
        )
        response.raise_for_status()
        access_token = response.json().get("access_token")
        if not access_token:
            raise RuntimeError("Yandex did not return an access token")
        return access_token