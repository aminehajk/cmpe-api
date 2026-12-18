from loguru import logger
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ei.cmpe.cmpe_api.config import get_database_settings

database_settings = get_database_settings()  # Get database settings

# GET database url from settings
DB_URL = database_settings.url
logger.debug(f"url read from database settings before create_engine: {DB_URL}")

engine = create_engine(DB_URL, echo=database_settings.echo, fast_executemany=True)

Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
