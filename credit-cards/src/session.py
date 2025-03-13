from sqlalchemy import create_engine
import os
from sqlalchemy.orm import sessionmaker

_engine = None
_Session = None


def get_engine():
    global _engine

    if _engine is None:
        db_user = os.environ["DB_USER"]
        db_pass = os.environ["DB_PASSWORD"]
        db_host = os.environ["DB_HOST"]
        db_port = os.environ["DB_PORT"]
        db_name = os.environ["DB_NAME"]
        url = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
        _engine = create_engine(url)

    return _engine


def get_session():
    global _Session

    if _Session is None:
        engine = get_engine()
        _Session = sessionmaker(bind=engine)

    return _Session()
