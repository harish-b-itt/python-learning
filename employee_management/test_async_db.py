import asyncio
import sys
from sqlalchemy import text

from employee_management.database import (
    AsyncSessionLocal,
    async_engine
)


async def main():

    try:
        async with AsyncSessionLocal() as db:

            result = await db.execute(
                text("SELECT COUNT(*) FROM employees")
            )

            print("Total employees:", result.scalar_one())

    finally:
        await async_engine.dispose()


if __name__ == "__main__":

    if sys.platform == "win32":
        asyncio.set_event_loop_policy(
            asyncio.WindowsSelectorEventLoopPolicy()
        )

    asyncio.run(main())