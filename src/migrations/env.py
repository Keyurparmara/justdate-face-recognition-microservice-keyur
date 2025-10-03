import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import Connection
from sqlalchemy import text

from app.recommendations.models import Base
from core.db import engine


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata
all_tenants = ["verificationmicroservice"]

def do_run_migrations(connection: Connection) -> None:
    for tenant_schema_name in all_tenants:
        connection.execute(text(f"CREATE SCHEMA IF NOT EXISTS {tenant_schema_name}"))
        # set search path on the connection, which ensures that
        # PostgreSQL will emit all CREATE / ALTER / DROP statements
        # in terms of this schema by default
        connection.execute(text('set search_path to "%s"' % tenant_schema_name))
        # in SQLAlchemy v2+ the search path change needs to be committed
        connection.commit()

        connection.dialect.default_schema_name = tenant_schema_name

        context.configure(
            connection=connection, target_metadata=target_metadata, version_table="auth_alembic_version", compare_type=True
        )
        with context.begin_transaction():
            context.run_migrations()


async def run_async_migrations() -> None:
    async with engine.connect() as connection:
        await connection.run_sync(do_run_migrations)
        await connection.commit()
    await engine.dispose()


if context.is_offline_mode():
    raise NotImplementedError("Offline migrations are not supported")
else:
    asyncio.run(run_async_migrations())
