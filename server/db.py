from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = None
SessionLocal = None


def init_engine(database_url):
    global engine, SessionLocal
    connect_args = {"check_same_thread": False} if database_url.startswith('sqlite') else {}
    engine = create_engine(database_url, connect_args=connect_args)
    SessionLocal = sessionmaker(bind=engine)
    # Create tables
    from .models import Base
    Base.metadata.create_all(engine)


def get_session():
    return SessionLocal()
