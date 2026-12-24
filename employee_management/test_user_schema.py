from pydantic import ValidationError

from .schemas.user_schema import UserCreate


try:

    user = UserCreate(
        username="  Arun123  ",
        email="ARUN@example.com",
        password="ExamplePassword123"
    )

    print(user)

except ValidationError as error:

    print(error.error_count())