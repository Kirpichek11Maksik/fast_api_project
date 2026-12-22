from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from excepction import DeviceNotFound, IssuanceConflict, SupplyNotFound
from models import DeviceIssue, Devices, Supply, SupplyIssue, UserProfile
from schema.device_models import DeviceSchema
from schema.issue_models import IssuedBracketSchema
from schema.supply_models import DeviceType
from service.cache_service import CacheServiceDevice


class IssueService:
    def __init__(self, session: AsyncSession, device_cache: CacheServiceDevice):
        self.session = session
        self.device_cache = device_cache

    async def issue_supply(
        self,
        supply_id: int,
        quantity: int,
        user_id: int,
        location: str,
        fullname: str,
        description: str | None,
    ) -> dict:
        supply = await self.session.scalar(
            select(Supply).where(Supply.id == supply_id).with_for_update()
        )
        if supply is None:
            raise SupplyNotFound
        if supply.device_type != DeviceType.BRACKET.value:
            raise IssuanceConflict

        issued_before = await self._get_issued_quantity(supply_id)
        stock_remaining = supply.quantity - issued_before
        if quantity > stock_remaining:
            raise IssuanceConflict

        ordered = supply.quantity
        issue = SupplyIssue(
            supply_id=supply_id,
            quantity=quantity,
            location=location,
            fullname=fullname,
            description=description,
            issued_by_user_id=user_id,
        )
        self.session.add(issue)
        await self.session.commit()
        await self.session.refresh(issue)

        issued = issued_before + quantity
        return {
            "id": issue.id,
            "supply_id": issue.supply_id,
            "quantity": issue.quantity,
            "location": issue.location,
            "fullname": issue.fullname,
            "description": issue.description,
            "issued_by_user_id": issue.issued_by_user_id,
            "issued_at": issue.issued_at,
            "ordered": ordered,
            "issued": issued,
            "stock_remaining": ordered - issued,
        }

    async def issue_device(
        self,
        device_id: int,
        user_id: int,
        location: str,
        fullname: str,
        description: str | None,
    ) -> DeviceIssue:
        device = await self.session.scalar(
            select(Devices).where(Devices.id == device_id).with_for_update()
        )
        if device is None:
            raise DeviceNotFound
        if device.device_type == DeviceType.BRACKET.value or device.status != "На складе":
            raise IssuanceConflict

        issue = await self.session.scalar(
            select(DeviceIssue).where(DeviceIssue.device_id == device_id)
        )
        if issue is not None:
            raise IssuanceConflict

        issue = DeviceIssue(
            device_id=device_id,
            location=location,
            fullname=fullname,
            description=description,
            issued_by=user_id,
        )
        device.status = "Выдан"
        self.session.add(issue)
        await self.session.commit()
        await self.session.refresh(issue)
        await self.device_cache.invalidate()
        return issue

    async def get_issued_devices(self) -> list[DeviceSchema]:
        rows = (
            await self.session.execute(
                select(Devices, DeviceIssue, UserProfile.username)
                .join(DeviceIssue, DeviceIssue.device_id == Devices.id)
                .outerjoin(UserProfile, UserProfile.id == DeviceIssue.issued_by)
                .order_by(DeviceIssue.issued_at.desc(), Devices.id)
            )
        ).all()
        return [
            DeviceSchema.model_validate(device).model_copy(
                update={
                    "issue_location": issue.location,
                    "issue_fullname": issue.fullname,
                    "issue_description": issue.description,
                    "issued_at": issue.issued_at,
                    "issued_by_user_id": issue.issued_by,
                    "issued_by_username": username,
                }
            )
            for device, issue, username in rows
        ]

    async def cancel_device_issue(self, device_id: int) -> bool:
        device = await self.session.scalar(
            select(Devices).where(Devices.id == device_id).with_for_update()
        )
        if device is None:
            return False

        issue = await self.session.scalar(
            select(DeviceIssue)
            .where(DeviceIssue.device_id == device_id)
            .with_for_update()
        )
        if issue is None:
            await self.session.rollback()
            raise IssuanceConflict

        device.status = "На складе"
        await self.session.delete(issue)
        await self.session.commit()
        await self.device_cache.invalidate()
        return True

    async def get_issued_brackets(self) -> list[IssuedBracketSchema]:
        rows = (
            await self.session.execute(
                select(
                    SupplyIssue,
                    Supply.brand,
                    Supply.supplier,
                    UserProfile.username,
                )
                .join(Supply, Supply.id == SupplyIssue.supply_id)
                .outerjoin(UserProfile, UserProfile.id == SupplyIssue.issued_by_user_id)
                .where(Supply.device_type == DeviceType.BRACKET.value)
                .order_by(SupplyIssue.issued_at.desc(), SupplyIssue.id.desc())
            )
        ).all()
        return [
            IssuedBracketSchema(
                id=issue.id,
                supply_id=issue.supply_id,
                brand=brand,
                supplier=supplier,
                quantity=issue.quantity,
                location=issue.location,
                fullname=issue.fullname,
                description=issue.description,
                issued_by_user_id=issue.issued_by_user_id,
                issued_by_username=username,
                issued_at=issue.issued_at,
            )
            for issue, brand, supplier, username in rows
        ]

    async def update_device_issue_details(
        self,
        device_id: int,
        user_id: int,
        changes: dict[str, str | None],
    ) -> dict[str, int | str | None] | None:
        issue = await self.session.scalar(
            select(DeviceIssue)
            .where(DeviceIssue.device_id == device_id)
            .with_for_update()
        )
        if issue is None:
            return None

        if "location" in changes:
            issue.location = changes["location"]
        if "description" in changes:
            issue.description = changes["description"]

        await self.session.commit()
        await self.device_cache.invalidate()
        return {
            "id": issue.id,
            "location": issue.location,
            "description": issue.description,
        }

    async def update_bracket_issue_details(
        self,
        issue_id: int,
        user_id: int,
        changes: dict[str, str | None],
    ) -> dict[str, int | str | None] | None:
        issue = await self.session.scalar(
            select(SupplyIssue)
            .join(Supply, Supply.id == SupplyIssue.supply_id)
            .where(
                SupplyIssue.id == issue_id,
                Supply.device_type == DeviceType.BRACKET.value,
            )
            .with_for_update()
        )
        if issue is None:
            return None

        if "location" in changes:
            issue.location = changes["location"]
        if "description" in changes:
            issue.description = changes["description"]

        await self.session.commit()
        return {
            "id": issue.id,
            "location": issue.location,
            "description": issue.description,
        }

    async def cancel_bracket_issue(self, issue_id: int) -> dict[str, int] | None:
        issue = await self.session.scalar(
            select(SupplyIssue)
            .where(SupplyIssue.id == issue_id)
            .with_for_update()
        )
        if issue is None:
            await self.session.rollback()
            return None

        supply = await self.session.scalar(
            select(Supply).where(Supply.id == issue.supply_id).with_for_update()
        )
        if supply is None:
            await self.session.rollback()
            raise SupplyNotFound
        if supply.device_type != DeviceType.BRACKET.value:
            await self.session.rollback()
            raise IssuanceConflict

        issued_before = await self._get_issued_quantity(supply.id)
        stock_remaining = supply.quantity - issued_before + issue.quantity
        restored_quantity = issue.quantity
        supply_id = supply.id
        await self.session.delete(issue)
        await self.session.commit()
        return {
            "issue_id": issue_id,
            "supply_id": supply_id,
            "restored_quantity": restored_quantity,
            "stock_remaining": stock_remaining,
        }

    async def _get_issued_quantity(self, supply_id: int) -> int:
        result = await self.session.execute(
            select(func.coalesce(func.sum(SupplyIssue.quantity), 0)).where(
                SupplyIssue.supply_id == supply_id
            )
        )
        return result.scalar_one()
