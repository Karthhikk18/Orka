import pytest
from httpx import AsyncClient, ASGITransport
from sqlmodel import SQLModel, Session, create_engine
from typing import AsyncGenerator

from app.main import app as fastapi_app
from app.database import get_db

from sqlalchemy.pool import StaticPool

# Isolated sqlite in-memory db for testing (StaticPool keeps single connection alive)
TEST_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

import app.database
import app.routers.runs
app.database.engine = test_engine
app.routers.runs.engine = test_engine

@pytest.fixture(scope="session", autouse=True)
def initialize_test_db():
    """Initializes in-memory test database tables."""
    SQLModel.metadata.create_all(test_engine)
    yield
    SQLModel.metadata.drop_all(test_engine)

@pytest.fixture
def db_session():
    """Provides an isolated db session for transactional test queries."""
    with Session(test_engine) as session:
        yield session

@pytest.fixture(autouse=True)
def override_db_dependency(db_session: Session):
    """Overrides the default FastAPI database dependency."""
    def _get_test_db():
        yield db_session
    
    fastapi_app.dependency_overrides[get_db] = _get_test_db
    yield
    fastapi_app.dependency_overrides.pop(get_db, None)

@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """Yields a configured asynchronous HTTP client targeting our FastAPI instance."""
    transport = ASGITransport(app=fastapi_app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
