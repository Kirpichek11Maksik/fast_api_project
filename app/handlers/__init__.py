from handlers.supply import router as supply_router
from handlers.device import router as device_router
from handlers.users import router as users_router
from handlers.auth import router as auth_router
from handlers.message import router as message_router
from handlers.issuance import router as issuance_router
from handlers.balance import router as balance_router
routers = [
    auth_router,users_router,message_router,
    supply_router,device_router,issuance_router,balance_router,]