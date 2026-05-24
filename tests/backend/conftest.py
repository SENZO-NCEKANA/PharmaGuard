"""
Pytest configuration and fixtures for backend tests.
"""
import pytest

# Note: TestClient should be imported from starlette.testclient,
# not fastapi.testclient
# from starlette.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# These imports will be available once the actual modules are implemented
# from app.main import app
# from app.db.base import Base
# from app.core.config import settings


# Database fixture for testing
@pytest.fixture(scope="function")
def db_session():
    """
    Create a fresh database session for each test.
    Uses in-memory SQLite for fast testing.
    """
    # Create in-memory SQLite database
    SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
    
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    # Create tables
    # Base.metadata.create_all(bind=engine)
    
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=engine
    )
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        # Base.metadata.drop_all(bind=engine)


# API client fixture
@pytest.fixture(scope="module")
def client():
    """
    Create a test client for the FastAPI application.
    
    Note: Uncomment the code below once dependencies are installed.
    TestClient should be imported from starlette.testclient:
    from starlette.testclient import TestClient
    """
    # with TestClient(app) as test_client:
    #     yield test_client
    return None


# Mock user fixture
@pytest.fixture
def mock_user():
    """
    Create a mock user for testing authentication.
    """
    return {
        "id": "test-user-id",
        "email": "test@example.com",
        "full_name": "Test User",
        "role": "user",
        "is_active": True,
    }


# Mock product fixture
@pytest.fixture
def mock_product():
    """
    Create a mock product for testing.
    """
    return {
        "id": "test-product-id",
        "product_name": "TestMed",
        "manufacturer": "TestPharma",
        "active_ingredient": "Paracetamol",
        "strength": "500mg",
        "schedule": "S0",
        "registration_number": "A12/3.4/5678",
    }


# Mock image fixture
@pytest.fixture
def mock_image():
    """
    Create a mock image for testing OCR and vision modules.
    """
    import io
    from PIL import Image
    
    # Create a simple test image
    img = Image.new('RGB', (100, 100), color='white')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    return img_bytes


# Mock embeddings fixture
@pytest.fixture
def mock_embeddings():
    """
    Create mock embeddings for testing vector search.
    """
    import numpy as np
    return np.random.rand(512).astype('float32')


# Environment variables for testing
@pytest.fixture(scope="session", autouse=True)
def set_test_env():
    """
    Set environment variables for testing.
    """
    import os
    os.environ["ENVIRONMENT"] = "testing"
    os.environ["DATABASE_URL"] = "sqlite:///:memory:"
    os.environ["SECRET_KEY"] = "test-secret-key"
    os.environ["JWT_SECRET_KEY"] = "test-jwt-secret"

# Made with Bob
