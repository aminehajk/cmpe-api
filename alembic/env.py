import os
from pathlib import Path
from dotenv import load_dotenv
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool
from sqlalchemy import URL, make_url

from loguru import logger 

from alembic import context
from ei.cmpe.cmpe_api.orm.models.base import Base

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# get DB_xxx variables from specific local config for developers and define sqlalchemy.url
load_dotenv("alembic/.env.local", override=False)

# get DB_xxx variables from ENV vars and define sqlalchemy.url
#percent_replaced_url = os.getenv('DB_URL')
database_dialect = os.getenv('DB_DIALECT')
database_driver = os.getenv('DB_DRIVER')
username = os.getenv('DB_USERNAME')
password = os.getenv('DB_PASSWORD')
host = os.getenv('DB_HOST')
database = os.getenv('DB_DATABASE')
port = os.getenv('DB_PORT')
logger.debug(f"database_dialect read from os (or local config file): {database_dialect}")
logger.debug(f"database_driver read from os (or local config file): {database_driver}")
logger.debug(f"username read from os (or local config file): {username}")
logger.debug(f"password read from os (or local config file): {password}")
logger.debug(f"host read from os (or local config file): {host}")
logger.debug(f"database read from os (or local config file): {database}")
logger.debug(f"port read from os (or local config file): {port}")

sqlalchemy_url = URL.create(
    drivername=database_dialect,
    username=username,
    password=password,
    host=host,
    port=int(port),
    database=database,
    query={"driver": database_driver, "TrustServerCertificate": "yes"}
)

stringified_sqlalchemy_url = sqlalchemy_url.render_as_string(
    hide_password=False
)

print(stringified_sqlalchemy_url)

# assert make_url round trip
assert make_url(stringified_sqlalchemy_url) == sqlalchemy_url

percent_replaced_url = stringified_sqlalchemy_url.replace("%", "%%")

# assert percent-interpolated plus make_url round trip
assert make_url(percent_replaced_url % {}) == sqlalchemy_url

if percent_replaced_url:
    config.set_main_option('sqlalchemy.url', percent_replaced_url)
    
# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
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
    url = config.get_main_option("sqlalchemy.url")
    logger.debug(f"url read in offline mode: {url}")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
