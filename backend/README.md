# Backend - Pharmaceutical Similarity Detection Platform

FastAPI-based backend for pharmaceutical similarity detection and post-market surveillance.

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- PostgreSQL 15+
- Redis (optional, for caching)

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt

# Copy environment variables
cp .env.example .env
# Edit .env with your configuration
```

### Database Setup

```bash
# Create database
createdb pharma_db

# Run migrations
alembic upgrade head
```

### Running the Server

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

API will be available at:
- **API:** http://localhost:8000
- **Docs:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 📁 Project Structure

```
backend/
├── app/
│   ├── api/              # API endpoints
│   │   └── v1/
│   │       ├── endpoints/
│   │       ├── deps.py
│   │       └── router.py
│   ├── core/             # Core configuration
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── logging.py
│   │   └── exceptions.py
│   ├── models/           # Database models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   ├── ocr/              # OCR module
│   ├── vision/           # Computer vision
│   ├── nlp/              # NLP processing
│   ├── risk/             # Risk assessment
│   ├── db/               # Database config
│   └── utils/            # Utilities
├── tests/                # Tests
├── requirements.txt      # Dependencies
└── alembic.ini          # Database migrations
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test types
pytest -m unit
pytest -m integration
pytest -m e2e

# Run specific test file
pytest tests/unit/test_services/test_name_similarity.py
```

## 🔧 Development

### Code Quality

```bash
# Format code
black app tests

# Lint code
ruff check app tests

# Type checking
mypy app

# Sort imports
isort app tests
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## 📚 API Documentation

### Core Endpoints

#### Health Check
```http
GET /health
```

#### Name Analysis
```http
POST /api/v1/analyze-name
Content-Type: application/json

{
  "name": "PainBloc",
  "active_ingredient": "Paracetamol",
  "manufacturer": "PharmaCo"
}
```

#### Packaging Analysis
```http
POST /api/v1/analyze-packaging
Content-Type: multipart/form-data

image: <file>
product_name: "PainBloc"
```

#### Surveillance Report
```http
POST /api/v1/surveillance/report
Content-Type: multipart/form-data

image: <file>
location: "Johannesburg"
notes: "Suspected counterfeit"
```

See full documentation at `/docs` when running the server.

## 🤖 AI Models

### OCR
- **Primary:** PaddleOCR
- **Fallback:** Tesseract
- **Languages:** English, Afrikaans

### Computer Vision
- **CLIP:** Multimodal embeddings
- **ViT:** Vision Transformer
- **ResNet50:** Feature extraction

### NLP
- **Sentence Transformers:** Text embeddings
- **BioBERT:** Medical domain
- **Phonetic:** Soundex, Metaphone

### Vector Search
- **FAISS:** Fast similarity search
- **Qdrant:** Production alternative

## 🔒 Security

- JWT authentication
- Bcrypt password hashing
- RBAC (Role-Based Access Control)
- Rate limiting
- Input validation
- SQL injection prevention

## 📊 Monitoring

- Structured JSON logging
- Sentry error tracking
- Custom metrics
- Audit trail logging

## 🌍 Deployment

### Docker

```bash
# Build image
docker build -t pharma-backend .

# Run container
docker run -p 8000:8000 pharma-backend
```

### Environment Variables

See `.env.example` for all configuration options.

## 📝 Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# View migration history
alembic history
```

## 🐛 Troubleshooting

### Common Issues

**Database connection error:**
```bash
# Check PostgreSQL is running
pg_isready

# Check connection string in .env
DATABASE_URL="postgresql://user:pass@localhost:5432/pharma_db"
```

**OCR not working:**
```bash
# Install PaddleOCR dependencies
pip install paddlepaddle paddleocr

# For Tesseract
sudo apt-get install tesseract-ocr
```

**GPU not detected:**
```bash
# Check CUDA installation
nvidia-smi

# Install GPU version of PyTorch
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/your-org/healthcare-ai/issues)
- **Documentation:** See `/docs` directory
- **Email:** support@pharma-platform.co.za

## 📄 License

MIT License - see LICENSE file for details.