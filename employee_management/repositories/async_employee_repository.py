from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.db_employee import EmployeeDB


class AsyncEmployeeRepository:

    async def bulk_create(
        self,
        db: AsyncSession,
        employees_data: list[dict]
    ) -> int:

        if not employees_data:
            return 0

        await db.execute(
            insert(EmployeeDB),
            employees_data
        )

        return len(employees_data)

    async def get_existing_phones(
        self,
        db: AsyncSession,
        phones: list[str]
    ) -> set[str]:

        if not phones:
            return set()

        statement = select(EmployeeDB.phone).where(
            EmployeeDB.phone.in_(phones)
        )

        result = await db.execute(statement)

        return set(result.scalars().all())