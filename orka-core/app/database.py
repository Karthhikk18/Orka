import logging
from sqlmodel import SQLModel, Session, create_engine
from app.config import settings

logger = logging.getLogger("orka.database")

sqlite_url = "sqlite:///./orka.db"
engine = create_engine(
    sqlite_url,
    connect_args={"check_same_thread": False},
    echo=False
)

def init_db():
    """Initializes tables in database synchronously."""
    SQLModel.metadata.create_all(engine)
    logger.info("SQLite database tables initialized successfully.")

def get_db():
    """Dependency to retrieve database session."""
    with Session(engine) as session:
        yield session
