import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from logger import setup_logging
from readyaml import RYS

load_dotenv()
properties = RYS.readyamlcontent()
is_dev = os.environ.get("ENVIRONMENT", "Development") == "Development"


class DatabaseConnection:
    def __init__(self):
        self.logger = setup_logging(__name__)
        if is_dev:
            self.dburl = properties["systemInfo"]["Database"]["databaseUrl"]
        else:
            self.dburl = os.environ.get("databaseUrl")
        self.min_pool_size = properties["systemInfo"]["Database"]["min_pool_size"]
        self.max_pool_size = properties["systemInfo"]["Database"]["max_pool_size"]
        self.engine = create_engine(self.dburl,echo=is_dev,pool_size=self.min_pool_size,max_overflow=self.max_pool_size)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.logger.info("Database engine created successfully")

    def get_db(self):
        session = self.SessionLocal()
        self.logger.debug("New DB session started")
        try:
            yield session
            session.commit()
            self.logger.debug("DB session committed")
        except Exception as e:
            session.rollback()
            self.logger.error("DB session rolled back due to error", exc_info=e)
            raise
        finally:
            session.close()
            self.logger.debug("DB session closed")
