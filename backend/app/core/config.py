"""
Application configuration using Pydantic Settings.
Loads configuration from environment variables.
"""
from pathlib import Path
from typing import List, Optional
from pydantic import Field, validator
from pydantic_settings import BaseSettings

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_ENV_FILE = _BACKEND_DIR / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    APP_NAME: str = "Pharma Similarity Platform"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "Pharmaceutical Similarity Detection Platform"
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql://pharma_user:pharma_password@localhost:5432/pharma_db",
        description="PostgreSQL database URL"
    )
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_ECHO: bool = False
    
    # Security
    SECRET_KEY: str = Field(
        default="your-super-secret-key-change-this-in-production",
        description="Secret key for JWT encoding"
    )
    JWT_SECRET_KEY: str = Field(
        default="your-jwt-secret-key-change-this-in-production",
        description="JWT secret key"
    )
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]
    
    # Azure Storage
    AZURE_STORAGE_CONNECTION_STRING: Optional[str] = None
    AZURE_STORAGE_CONTAINER: str = "packaging-images"
    AZURE_STORAGE_MAX_SIZE_MB: int = 10
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: Optional[str] = None
    REDIS_MAX_CONNECTIONS: int = 10
    
    # AI Models
    MODEL_CACHE_DIR: str = "./models"
    USE_GPU: bool = False
    CLIP_MODEL_NAME: str = "ViT-B/32"
    SENTENCE_TRANSFORMER_MODEL: str = "all-MiniLM-L6-v2"
    BIOBERT_MODEL: str = "dmis-lab/biobert-v1.1"
    
    # IBM Watson (Bob - for development assistance)
    IBM_WATSON_API_KEY: Optional[str] = None
    IBM_WATSON_URL: Optional[str] = None
    IBM_WATSON_VERSION: str = "2021-08-01"
    IBM_WATSON_NLU_MODEL_ID: Optional[str] = None
    IBM_WATSON_VISUAL_RECOGNITION_MODEL_ID: Optional[str] = None
    IBM_WATSON_LANGUAGE_TRANSLATOR_MODEL_ID: Optional[str] = None
    
    # OpenAI (for pharmaceutical text analysis)
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4"
    OPENAI_MAX_TOKENS: int = 2000
    OPENAI_TEMPERATURE: float = 0.7

    # Google Gemini (standalone agents / gemini_client.py)
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_PRO_MODEL: str = "gemini-2.5-pro"
    
    # Demo Mode (use mock responses instead of live AI)
    DEMO_MODE: bool = False

    # Analysis provider: gemini (default) or openai (legacy)
    ANALYSIS_PROVIDER: str = "gemini"

    # Agent chat
    AGENT_MAX_HISTORY: int = 20

    # Celery / background tasks
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
    CELERY_TASK_SOFT_TIME_LIMIT: int = 120
    CELERY_TASK_TIME_LIMIT: int = 300

    # Scheduled monitoring / duplicate scans
    SCAN_SIMILARITY_THRESHOLD: float = 30.0  # NLP combined_score cutoff for duplicate detection
    NIGHTLY_SCAN_ENABLED: bool = True

    # RAG (Retrieval-Augmented Generation)
    RAG_ENABLED: bool = True
    RAG_TOP_K: int = 3
    RAG_EMBEDDINGS_PATH: str = "data/embeddings/rag_embeddings.npy"
    RAG_METADATA_PATH: str = "data/embeddings/rag_metadata.json"

    # Document ingestion (uploaded regulatory documents)
    DOCUMENTS_DIR: str = "data/documents"
    
    # OCR
    OCR_ENGINE: str = "paddleocr"
    OCR_LANGUAGES: str = "en,af"
    TESSERACT_PATH: str = "/usr/bin/tesseract"
    
    # Vector Database
    VECTOR_DB_TYPE: str = "faiss"
    FAISS_INDEX_PATH: str = "./data/embeddings/faiss_index"
    QDRANT_URL: Optional[str] = None
    QDRANT_API_KEY: Optional[str] = None
    QDRANT_COLLECTION_NAME: str = "pharma_embeddings"
    
    # Similarity Thresholds
    NAME_SIMILARITY_THRESHOLD: float = 0.75
    PACKAGING_SIMILARITY_THRESHOLD: float = 0.80
    PHONETIC_SIMILARITY_THRESHOLD: float = 0.85
    SEMANTIC_SIMILARITY_THRESHOLD: float = 0.70
    
    # Risk Scoring Weights
    RISK_WEIGHT_NAME: float = 0.30
    RISK_WEIGHT_PACKAGING: float = 0.40
    RISK_WEIGHT_REGULATORY: float = 0.30
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_FILE_PATH: str = "./logs/app.log"
    LOG_ROTATION: str = "10 MB"
    LOG_RETENTION: str = "30 days"
    
    # Sentry
    SENTRY_DSN: Optional[str] = None
    SENTRY_ENVIRONMENT: str = "development"
    SENTRY_TRACES_SAMPLE_RATE: float = 0.1
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000
    
    # Regulatory API
    SA_REGULATOR_API_URL: Optional[str] = None
    SA_REGULATOR_API_KEY: Optional[str] = None
    SA_REGULATOR_TIMEOUT_SECONDS: int = 30
    
    # Email
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: str = "noreply@pharma-platform.co.za"
    
    # Monitoring
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    
    # Feature Flags
    ENABLE_SURVEILLANCE_MODULE: bool = True
    ENABLE_MOBILE_API: bool = False
    ENABLE_BATCH_PROCESSING: bool = False
    
    # Performance
    MAX_UPLOAD_SIZE_MB: int = 10
    IMAGE_PROCESSING_TIMEOUT_SECONDS: int = 30
    API_TIMEOUT_SECONDS: int = 60
    WORKER_PROCESSES: int = 4
    
    # Development
    RELOAD: bool = True
    WORKERS: int = 1
    
    @validator("CORS_ORIGINS", pre=True)
    def parse_cors_origins(cls, v):
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    class Config:
        env_file = str(_ENV_FILE)
        case_sensitive = True


# Create global settings instance
settings = Settings()

# Made with Bob
