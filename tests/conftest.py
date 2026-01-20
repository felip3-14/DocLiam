import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from app.db import Base, get_db
from app.main import app
from app.models import Doctor, Patient

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create test database tables and session."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Create test client with database override."""
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def doctor(db):
    """Create test doctor."""
    doc = Doctor(name="Dr. Test", specialty="Cardiology")
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@pytest.fixture
def patient1(db):
    """Create test patient 1."""
    p = Patient(name="Patient One", phone_e164="+1234567890", whatsapp_e164="+1234567890")
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@pytest.fixture
def patient2(db):
    """Create test patient 2."""
    p = Patient(name="Patient Two", phone_e164="+0987654321", whatsapp_e164="+0987654321")
    db.add(p)
    db.commit()
    db.refresh(p)
    return p
