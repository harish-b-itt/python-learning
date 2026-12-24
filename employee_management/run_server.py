import asyncio
import sys
import uvicorn


async def main():

    config = uvicorn.Config(
        "employee_management.api.main:app",
        host="127.0.0.1",
        port=8000
    )

    server = uvicorn.Server(config)

    await server.serve()


if __name__ == "__main__":

    if sys.platform == "win32":
        asyncio.set_event_loop_policy(
            asyncio.WindowsSelectorEventLoopPolicy()
        )

    asyncio.run(main())