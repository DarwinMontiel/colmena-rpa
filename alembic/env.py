from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from colmena_rpa.config import get_settings
from colmena_rpa.persistence.tables import metadata

config = context.config
# Aplica la sección de logging de alembic.ini (sin ella, `alembic upgrade` no informa nada).
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)
# ConfigParser interpreta «%»: una contraseña codificada (p. ej. %40) rompería la migración.
config.set_main_option("sqlalchemy.url", get_settings().database_url.replace("%", "%%"))
target_metadata = metadata


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
