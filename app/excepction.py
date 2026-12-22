class AppException(Exception):
    status_code = 400
    detail = "Error"

class UserNotFound(AppException):
    status_code = 404
    detail = "User not found"

class UserNotNew(AppException):
    status_code = 401
    detail = "Такой юзер существует"

class UserNotCorrectPassword(AppException):
    status_code = 401
    detail = "Неправильный логин или пароль"

class EmailAlreadyExistsError(AppException):
    status_code = 409
    detail = "Email зарегистрирован используйте другой"

class InvalidLoginCode(AppException):
    status_code = 401
    detail = "Неверный или просроченный код входа"

class TokenNoCorrect(AppException):
    status_code = 401
    detail = "Токен некорректен"

class TokenHasExpired(AppException):
    status_code = 401
    detail = "Токен истёк"
class YandexEmailMissing(AppException):
    status_code = 404
    detail = "В аккаунте Яндекса не указан email"

class DeviceNotFound(AppException):
    status_code = 404
    detail = "Девайс не найден"

class SupplyNotFound(AppException):
    status_code = 404
    detail = "Поставка не найдена"

class IssuanceConflict(AppException):
    status_code = 409
    detail = "Конфликт при выдаче"