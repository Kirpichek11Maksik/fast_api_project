from fastapi import Depends, HTTPException, Request, Security, security, status
import jwt
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.cache import get_redis_connection
from infrastructure.database.accessor import SessionLocal
from client.mail import MailClient
from setting import Settings
from service.cache_service import CacheServiceSupply, CacheServiceDevice
from service.device_service import DeviceService
from service.supply_service import SupplyService
from service.user_service import UserService
from service.auth_service import SECRET_KEY, AuthService
from service.issuance_service import IssueService
from service.payment_service import PaymentService
from service.balance_service import BalanceService
from excepction import TokenHasExpired, TokenNoCorrect

async def get_db():
    async with SessionLocal() as session:
        yield session

async def get_email_client():
    return MailClient(settings = Settings())

async def get_cache_service() -> CacheServiceSupply:
    return CacheServiceSupply(get_redis_connection())

async def get_cache_device_service() -> CacheServiceDevice:
    return CacheServiceDevice(get_redis_connection())


async def get_device_service(session: AsyncSession = Depends(get_db),
                             device_cache: CacheServiceDevice = Depends(get_cache_device_service)) -> DeviceService:
    return DeviceService(session, device_cache)

async def get_supplies_service(
    session: AsyncSession = Depends(get_db),
    supply_cache: CacheServiceSupply = Depends(get_cache_service),
) -> SupplyService:
    return SupplyService(session, supply_cache)

async def get_issue_supply(
    session: AsyncSession = Depends(get_db),
    device_cache: CacheServiceDevice = Depends(get_cache_device_service),
) -> IssueService:
    return IssueService(session, device_cache)

async def get_payment_service(
    session: AsyncSession = Depends(get_db),
    supply_cache: CacheServiceSupply = Depends(get_cache_service),
) -> PaymentService:
    return PaymentService(session, supply_cache)

async def get_balance_service(
    session: AsyncSession = Depends(get_db),
) -> BalanceService:
    return BalanceService(session)

async def get_user_service(session: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(session)

async def get_auth_service(
    user_service: UserService = Depends(get_user_service),
    mail_client: MailClient = Depends(get_email_client)
) -> AuthService:
    return AuthService(user_service, mail_client)

reusable_oauth2 = security.HTTPBearer()

async def get_request_user_id(
    token: security.HTTPAuthorizationCredentials = Depends(reusable_oauth2),
) -> int:
    try:
        payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=["HS256"])
        return payload["user_id"]
    except jwt.ExpiredSignatureError:
        raise TokenHasExpired
    except (jwt.PyJWTError, KeyError):
        raise TokenNoCorrect