import employee_management.models
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context
from employee_management.models.db_user import UserDB
import os

from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

from employee_management.database import Base, engine

from employee_management.models.db_employee import EmployeeDB
from employee_management.models.db_task import TaskDB

migration_engine = create_engine(
    engine.url.set(
        database=os.getenv(
            "MIGRATION_DB_NAME",
            engine.url.database
        )
    ),
    poolclass=NullPool
)

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
# target_metadata = None
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    # url = config.get_main_option("sqlalchemy.url")
    url = engine.url
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:

    # uses sqlalchemy engine for connection
    with engine.connect() as connection:

        context.configure(
            connection=connection, #Actual postgreSQL DB connection
            target_metadata=target_metadata  # Expected structure from sqlalchemy model for new miogration
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline() # offline mode generate scripts for migration
else:
    run_migrations_online() # connects to postgre and does the online transactipon for migration
