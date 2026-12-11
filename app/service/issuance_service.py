from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from models import DeviceIssue, Devices, IssueLocationHistory, Supply, SupplyIssue, UserProfile
from schema.device_models import DeviceSchema
from schema.issue_models import IssueLocationHistorySchema, IssuedBracketSchema
from schema.supply_models import DeviceType
from excepction import DeviceNotFound, SupplyNotFound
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
        if quantity <= 0:
            raise ValueError("Количество выдаваемых кронштейнов должно быть больше нуля")
        location = location.strip()
        if not location:
            raise ValueError("Укажите локацию выдачи")
        if len(location) > 255:
            raise ValueError("Длина локации не должна превышать 255 символов")
        fullname = fullname.strip()
        if not fullname:
            raise ValueError("Укажите, кому выдаются кронштейны")
        if len(fullname) > 255:
            raise ValueError("Длина имени получателя не должна превышать 255 символов")
        if description is not None:
            description = description.strip()
            if len(description) > 1000:
                raise ValueError("Длина описания не должна превышать 1000 символов")
            description = description or None

        supply = await self.session.scalar(
            select(Supply).where(Supply.id == supply_id).with_for_update()
        )
        if supply is None:
            raise SupplyNotFound
        if supply.device_type != DeviceType.BRACKET.value:
            raise ValueError("Журнал выдачи доступен только для кронштейнов")

        issued_before = await self._get_issued_quantity(supply_id)
        stock_remaining = supply.quantity - issued_before
        if quantity > stock_remaining:
            raise ValueError("Нельзя выдать больше кронштейнов, чем есть на складе")

        ordered = supply.quantity
        issue = SupplyIssue(
            supply_id=supply_id,
            quantity=quantity,
            location=location,
            fullname=fullname,
            description=description,
            issued_by=user_id,
        )
        self.session.add(issue)
        await self.session.flush()
        self.session.add(
            IssueLocationHistory(
                supply_issue_id=issue.id,
                location=location,
                changed_by_id=user_id,
            )
        )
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
            "issued_by": issue.issued_by,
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
        location = location.strip()
        if not location:
            raise ValueError("Укажите локацию выдачи")
        if len(location) > 255:
            raise ValueError("Длина локации не должна превышать 255 символов")
        fullname = fullname.strip()
        if not fullname:
            raise ValueError("Укажите, кому выдаётся устройство")
        if len(fullname) > 255:
            raise ValueError("Длина имени получателя не должна превышать 255 символов")
        if description is not None:
            description = description.strip()
            if len(description) > 1000:
                raise ValueError("Длина описания не должна превышать 1000 символов")
            description = description or None

        device = await self.session.scalar(
            select(Devices).where(Devices.id == device_id).with_for_update()
        )
        if device is None:
            raise DeviceNotFound
        if device.device_type == DeviceType.BRACKET.value:
            raise ValueError("Кронштейны выдаются по количеству, а не по устройствам")
        if device.status != "На складе":
            raise ValueError("Устройство уже выдано")

        existing_issue = await self.session.scalar(
            select(DeviceIssue.id).where(DeviceIssue.device_id == device_id)
        )
        if existing_issue is not None:
            raise ValueError("Устройство уже выдано")

        issue = DeviceIssue(
            device_id=device_id,
            location=location,
            fullname=fullname,
            description=description,
            issued_by=user_id,
        )
        device.status = "Выдан"
        self.session.add(issue)
        await self.session.flush()
        self.session.add(
            IssueLocationHistory(
                device_issue_id=issue.id,
                location=location,
                changed_by_id=user_id,
            )
        )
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
                    "issued_by_id": issue.issued_by,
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
            raise ValueError("Устройство не выдано")

        device.status = "На складе"
        await self.session.execute(
            delete(IssueLocationHistory).where(
                IssueLocationHistory.device_issue_id == issue.id
            )
        )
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
                .outerjoin(UserProfile, UserProfile.id == SupplyIssue.issued_by)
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
                issued_by_id=issue.issued_by,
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
            location = changes["location"]
            if not isinstance(location, str) or not location.strip():
                raise ValueError("Место не может быть пустым")
            location = location.strip()
            if len(location) > 255:
                raise ValueError("Длина места не должна превышать 255 символов")
            if location != issue.location:
                issue.location = location
                self.session.add(
                    IssueLocationHistory(
                        device_issue_id=issue.id,
                        location=location,
                        changed_by_id=user_id,
                    )
                )
        if "description" in changes:
            description = changes["description"]
            if description is not None:
                description = description.strip()
                if len(description) > 1000:
                    raise ValueError("Длина описания не должна превышать 1000 символов")
            issue.description = description or None

        await self.session.commit()
        await self.device_cache.invalidate()
        return {"id": issue.id, "location": issue.location, "description": issue.description}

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
            location = changes["location"]
            if not isinstance(location, str) or not location.strip():
                raise ValueError("Место не может быть пустым")
            location = location.strip()
            if len(location) > 255:
                raise ValueError("Длина места не должна превышать 255 символов")
            if location != issue.location:
                issue.location = location
                self.session.add(
                    IssueLocationHistory(
                        supply_issue_id=issue.id,
                        location=location,
                        changed_by_id=user_id,
                    )
                )
        if "description" in changes:
            description = changes["description"]
            if description is not None:
                description = description.strip()
                if len(description) > 1000:
                    raise ValueError("Длина описания не должна превышать 1000 символов")
            issue.description = description or None

        await self.session.commit()
        return {"id": issue.id, "location": issue.location, "description": issue.description}

    async def get_device_location_history(
        self,
        device_id: int,
    ) -> list[IssueLocationHistorySchema] | None:
        issue_id = await self.session.scalar(
            select(DeviceIssue.id).where(DeviceIssue.device_id == device_id)
        )
        if issue_id is None:
            return None
        rows = (
            await self.session.execute(
                select(IssueLocationHistory, UserProfile.username)
                .outerjoin(
                    UserProfile,
                    UserProfile.id == IssueLocationHistory.changed_by_id,
                )
                .where(IssueLocationHistory.device_issue_id == issue_id)
                .order_by(IssueLocationHistory.changed_at, IssueLocationHistory.id)
            )
        ).all()
        return [
            IssueLocationHistorySchema(
                id=history.id,
                location=history.location,
                changed_by_id=history.changed_by_id,
                changed_by_username=username,
                changed_at=history.changed_at,
            )
            for history, username in rows
        ]

    async def get_bracket_location_history(
        self,
        issue_id: int,
    ) -> list[IssueLocationHistorySchema] | None:
        is_bracket_issue = await self.session.scalar(
            select(SupplyIssue.id)
            .join(Supply, Supply.id == SupplyIssue.supply_id)
            .where(
                SupplyIssue.id == issue_id,
                Supply.device_type == DeviceType.BRACKET.value,
            )
        )
        if is_bracket_issue is None:
            return None
        rows = (
            await self.session.execute(
                select(IssueLocationHistory, UserProfile.username)
                .outerjoin(
                    UserProfile,
                    UserProfile.id == IssueLocationHistory.changed_by_id,
                )
                .where(IssueLocationHistory.supply_issue_id == issue_id)
                .order_by(IssueLocationHistory.changed_at, IssueLocationHistory.id)
            )
        ).all()
        return [
            IssueLocationHistorySchema(
                id=history.id,
                location=history.location,
                changed_by_id=history.changed_by_id,
                changed_by_username=username,
                changed_at=history.changed_at,
            )
            for history, username in rows
        ]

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
            raise ValueError("Запись не относится к выдаче кронштейнов")

        issued_before = await self._get_issued_quantity(supply.id)
        stock_remaining = supply.quantity - issued_before + issue.quantity
        restored_quantity = issue.quantity
        supply_id = supply.id
        await self.session.execute(
            delete(IssueLocationHistory).where(
                IssueLocationHistory.supply_issue_id == issue.id
            )
        )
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