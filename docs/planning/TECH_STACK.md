# Technology Stack & Dependencies

> **This plan was written in May 2026, before the build.** It describes things that were never built, such as login, a mobile app and Azure storage. The [README](../../README.md) describes the app as it is.

**Project:** Pharmaceutical Similarity Detection Platform  
**Version:** 1.0  
**Last Updated:** 2026-05-16

---

## Backend Stack

### Core Framework

```toml
[tool.poetry.dependencies]
python = "^3.12"
fastapi = "^0.110.0"
uvicorn = {extras = ["standard"], version = "^0.27.0"}
pydantic = "^2.6.0"
pydantic-settings = "^2.1.0"
```

**Why FastAPI?**
- High performance (async/await support)
- Automatic API documentation (OpenAPI/Swagger)
- Built-in data validation (Pydantic)
- Type hints support
- Easy testing

---

### Database & ORM

```toml
sqlalchemy = "^2.0.25"
alembic = "^1.13.0"
asyncpg = "^0.29.0"  # PostgreSQL async driver
psycopg2-binary = "^2.9.9"  # PostgreSQL sync driver
```

**Database Choice: PostgreSQL 15+**
- Robust and reliable
- pgvector extension for vector storage
- JSON support for flexible data
- Strong ACID compliance
- Excellent for audit trails

---

### Authentication & Security

```toml
python-jose = {extras = ["cryptography"], version = "^3.3.0"}
passlib = {extras = ["bcrypt"], version = "^1.7.4"}
python-multipart = "^0.0.6"
bcrypt = "^4.1.2"
```

**Security Features:**
- JWT token-based authentication
- Bcrypt password hashing
- CORS middleware
- Rate limiting
- Input validation

---

### OCR Engines

```toml
paddleocr = "^2.7.0"
paddlepaddle = "^2.6.0"
pytesseract = "^0.3.10"
opencv-python = "^4.9.0"
pillow = "^10.2.0"
```

**OCR Strategy:**
- **Primary:** PaddleOCR (better accuracy for complex layouts)
- **Fallback:** Tesseract (reliable, widely used)
- **Preprocessing:** OpenCV for image enhancement

**Language Support:**
- English
- Afrikaans
- Future: isiZulu

---

### Computer Vision & AI Models

```toml
torch = "^2.2.0"
torchvision = "^0.17.0"
transformers = "^4.37.0"
sentence-transformers = "^2.3.0"
open-clip-torch = "^2.24.0"
timm = "^0.9.12"
```

**Vision Models:**
- **CLIP:** Multimodal embeddings (text + image)
- **ViT:** Vision Transformer for image features
- **ResNet50:** Fallback for feature extraction

**NLP Models:**
- **Sentence Transformers:** Text embeddings
- **BioBERT:** Medical/pharmaceutical domain
- **Custom fine-tuned models:** For pharmaceutical names

---

### NLP & Text Processing

```toml
python-Levenshtein = "^0.23.0"
jellyfish = "^1.0.3"
phonetics = "^1.0.5"
fuzzywuzzy = "^0.18.0"
```

**Text Similarity Algorithms:**
- Levenshtein distance
- Jaro-Winkler similarity
- Soundex (phonetic)
- Double Metaphone (phonetic)
- Fuzzy matching

---

### Vector Database

```toml
faiss-cpu = "^1.7.4"  # MVP
# faiss-gpu = "^1.7.4"  # Production with GPU
# qdrant-client = "^1.7.0"  # Production alternative
```

**Vector Search Strategy:**
- **MVP:** FAISS (Facebook AI Similarity Search)
  - Fast, efficient
  - No external service needed
  - Good for < 1M vectors
  
- **Production:** Qdrant or Pinecone
  - Scalable to millions of vectors
  - Cloud-hosted option
  - Advanced filtering

---

### Image Processing

```toml
opencv-python = "^4.9.0"
pillow = "^10.2.0"
scikit-image = "^0.22.0"
numpy = "^1.26.0"
```

**Image Operations:**
- Preprocessing (rotation, normalization)
- Color extraction
- Layout analysis
- Feature extraction

---

### Data Validation & Serialization

```toml
pydantic = "^2.6.0"
email-validator = "^2.1.0"
python-dateutil = "^2.8.2"
```

---

### HTTP & API Clients

```toml
httpx = "^0.26.0"
aiohttp = "^3.9.0"
requests = "^2.31.0"
```

---

### File Storage

```toml
boto3 = "^1.34.0"  # AWS S3 / Azure Blob compatible
azure-storage-blob = "^12.19.0"  # Azure Blob Storage
```

**Storage Strategy:**
- Azure Blob Storage (primary for South Africa region)
- S3-compatible interface
- Signed URLs for secure access
- Image versioning

---

### Caching

```toml
redis = "^5.0.1"
hiredis = "^2.3.2"
```

**Caching Use Cases:**
- API response caching
- Session storage
- Rate limiting
- Temporary data storage

---

### Logging & Monitoring

```toml
loguru = "^0.7.2"
python-json-logger = "^2.0.7"
sentry-sdk = {extras = ["fastapi"], version = "^1.40.0"}
```

**Logging Strategy:**
- Structured JSON logging
- Correlation IDs for request tracing
- Error tracking with Sentry
- Audit trail logging

---

### Testing

```toml
pytest = "^7.4.4"
pytest-asyncio = "^0.23.3"
pytest-cov = "^4.1.0"
pytest-mock = "^3.12.0"
httpx = "^0.26.0"  # For testing async endpoints
faker = "^22.0.0"
```

**Testing Strategy:**
- Unit tests for all modules
- Integration tests for API
- E2E tests for workflows
- Minimum 80% coverage

---

### Code Quality

```toml
ruff = "^0.1.14"
black = "^24.1.0"
mypy = "^1.8.0"
isort = "^5.13.2"
```

**Quality Standards:**
- Ruff for fast linting
- Black for code formatting
- MyPy for type checking
- Isort for import sorting

---

### Development Tools

```toml
ipython = "^8.20.0"
jupyter = "^1.0.0"
python-dotenv = "^1.0.0"
```

---

## Frontend Stack

### Core Framework

```json
{
  "dependencies": {
    "next": "^14.1.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "typescript": "^5.3.3"
  }
}
```

**Why Next.js 14?**
- Server-side rendering (SSR)
- App Router for better performance
- Built-in optimization
- TypeScript support
- API routes

---

### UI Framework

```json
{
  "dependencies": {
    "tailwindcss": "^3.4.1",
    "@radix-ui/react-dialog": "^1.0.5",
    "@radix-ui/react-dropdown-menu": "^2.0.6",
    "@radix-ui/react-select": "^2.0.0",
    "@radix-ui/react-tabs": "^1.0.4",
    "class-variance-authority": "^0.7.0",
    "clsx": "^2.1.0",
    "tailwind-merge": "^2.2.0"
  }
}
```

**UI Strategy:**
- Tailwind CSS for styling
- shadcn/ui for components
- Radix UI for accessibility
- Responsive design

---

### Data Visualization

```json
{
  "dependencies": {
    "recharts": "^2.10.3",
    "d3": "^7.8.5",
    "@visx/visx": "^3.10.0"
  }
}
```

**Visualization Components:**
- Similarity heatmaps
- Risk gauges
- Timeline charts
- Comparison views

---

### State Management

```json
{
  "dependencies": {
    "@tanstack/react-query": "^5.17.19",
    "zustand": "^4.5.0"
  }
}
```

**State Strategy:**
- React Query for server state
- Zustand for client state
- Context API for auth

---

### Forms & Validation

```json
{
  "dependencies": {
    "react-hook-form": "^7.49.3",
    "zod": "^3.22.4",
    "@hookform/resolvers": "^3.3.4"
  }
}
```

**Form Handling:**
- React Hook Form for performance
- Zod for schema validation
- Type-safe forms

---

### HTTP Client

```json
{
  "dependencies": {
    "axios": "^1.6.5"
  }
}
```

---

### Image Handling

```json
{
  "dependencies": {
    "react-dropzone": "^14.2.3",
    "react-image-crop": "^11.0.5",
    "sharp": "^0.33.2"
  }
}
```

---

### Development Tools

```json
{
  "devDependencies": {
    "@types/node": "^20.11.5",
    "@types/react": "^18.2.48",
    "@types/react-dom": "^18.2.18",
    "eslint": "^8.56.0",
    "eslint-config-next": "^14.1.0",
    "prettier": "^3.2.4",
    "prettier-plugin-tailwindcss": "^0.5.11"
  }
}
```

---

## DevOps & Infrastructure

### Containerization

```dockerfile
# Docker
FROM python:3.12-slim
FROM node:18-alpine
```

**Container Strategy:**
- Multi-stage builds
- Separate containers for backend/frontend
- Docker Compose for local dev
- Kubernetes for production (optional)

---

### CI/CD

```yaml
# GitHub Actions
- uses: actions/setup-python@v5
- uses: actions/setup-node@v4
- uses: docker/build-push-action@v5
```

**Pipeline Stages:**
1. Lint & format check
2. Type checking
3. Unit tests
4. Integration tests
5. Security scan
6. Build Docker images
7. Deploy to staging/production

---

### Cloud Infrastructure (Azure)

**Services:**
- Azure App Service (Backend)
- Azure Static Web Apps (Frontend)
- Azure Database for PostgreSQL
- Azure Blob Storage
- Azure Container Registry
- Azure Key Vault (secrets)
- Azure Monitor (logging)
- Azure Application Insights (monitoring)

**Region:** South Africa North (Johannesburg)

---

### Monitoring & Logging

**Tools:**
- Sentry (error tracking)
- Azure Monitor (infrastructure)
- Application Insights (APM)
- Grafana (dashboards)
- Prometheus (metrics)

---

## AI/ML Infrastructure

### Model Hosting

**Options:**
1. **Self-hosted on GPU VM**
   - Azure NC-series VM
   - NVIDIA T4 or A100 GPU
   - Docker container with CUDA

2. **Serverless (Future)**
   - Azure ML endpoints
   - AWS SageMaker
   - Hugging Face Inference API

---

### Model Storage

**Strategy:**
- Azure Blob Storage for model files
- Model versioning
- A/B testing capability
- Rollback support

---

### Model Serving

```python
# FastAPI with model loading
from transformers import AutoModel
import torch

model = AutoModel.from_pretrained("model-name")
model.eval()
```

**Optimization:**
- Model quantization
- ONNX runtime
- Batch inference
- GPU acceleration

---

## Database Schema Extensions

### PostgreSQL Extensions

```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgvector";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For fuzzy text search
```

---

## Development Environment

### Required Software

| Software | Version | Purpose |
|----------|---------|---------|
| Python | 3.12+ | Backend development |
| Node.js | 18+ | Frontend development |
| Docker | 24+ | Containerization |
| PostgreSQL | 15+ | Database |
| Git | 2.40+ | Version control |
| VS Code | Latest | IDE (recommended) |

---

### VS Code Extensions (Recommended)

- Python
- Pylance
- ESLint
- Prettier
- Tailwind CSS IntelliSense
- Docker
- GitLens
- Thunder Client (API testing)

---

## Environment Variables

### Backend (.env)

```bash
# Application
APP_NAME="Pharma Similarity Platform"
APP_VERSION="1.0.0"
ENVIRONMENT="development"  # development, staging, production

# Database
DATABASE_URL="postgresql://user:pass@localhost:5432/pharma_db"
DATABASE_POOL_SIZE=20

# Security
SECRET_KEY="your-secret-key-here"
JWT_SECRET_KEY="your-jwt-secret"
JWT_ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
CORS_ORIGINS=["http://localhost:3000"]

# Storage
AZURE_STORAGE_CONNECTION_STRING="..."
AZURE_STORAGE_CONTAINER="packaging-images"

# Redis
REDIS_URL="redis://localhost:6379/0"

# AI Models
MODEL_CACHE_DIR="/app/models"
USE_GPU=true

# Logging
LOG_LEVEL="INFO"
SENTRY_DSN="..."

# SAHPRA
SAHPRA_API_KEY="..."  # If available
```

### Frontend (.env.local)

```bash
NEXT_PUBLIC_API_URL="http://localhost:8000"
NEXT_PUBLIC_APP_NAME="Pharma Similarity Platform"
NEXT_PUBLIC_ENVIRONMENT="development"
```

---

## Performance Targets

### Backend

| Metric | Target | Notes |
|--------|--------|-------|
| API Response Time | < 2s | 95th percentile |
| OCR Processing | < 5s | Per image |
| Vector Search | < 500ms | Per query |
| Concurrent Users | 100+ | MVP target |
| Throughput | 1000 req/min | Peak load |

### Frontend

| Metric | Target | Notes |
|--------|--------|-------|
| First Contentful Paint | < 1.5s | |
| Time to Interactive | < 3s | |
| Lighthouse Score | > 90 | Performance |

---

## Security Considerations

### Backend Security

- JWT token expiration
- Password hashing (bcrypt)
- SQL injection prevention (ORM)
- XSS prevention (input validation)
- CSRF protection
- Rate limiting
- File upload validation
- Secure headers

### Frontend Security

- Content Security Policy
- HTTPS only
- Secure cookies
- XSS prevention
- Input sanitization
- Authentication state management

---

## Compliance Requirements

### POPIA (South Africa)

- Data encryption at rest
- Data encryption in transit
- Access control
- Audit logging
- Data retention policies
- User consent management
- Right to deletion

### SAHPRA

- Audit trail for all analyses
- Explainable AI outputs
- Regulatory documentation
- Version control for algorithms
- Validation documentation

---

## Cost Estimation

### Development Phase (16 weeks)

| Item | Cost |
|------|------|
| Development Team | $80,000 - $120,000 |
| Azure Infrastructure (Dev) | $500 - $1,000 |
| Tools & Licenses | $500 - $1,000 |
| **Total** | **$81,000 - $122,000** |

### Monthly Operating Costs (Production)

| Item | Cost |
|------|------|
| Azure App Service | $200 - $400 |
| Azure PostgreSQL | $100 - $200 |
| Azure Blob Storage | $50 - $100 |
| GPU VM | $300 - $500 |
| Qdrant Cloud | $100 - $200 |
| Monitoring & Logging | $50 - $100 |
| **Total** | **$800 - $1,500/month** |

---

## Scalability Plan

### Phase 1: MVP (0-1000 users)
- Single backend instance
- Shared PostgreSQL
- FAISS for vectors
- Basic monitoring

### Phase 2: Growth (1000-10000 users)
- Multiple backend instances
- Load balancer
- Dedicated PostgreSQL
- Qdrant for vectors
- Advanced monitoring

### Phase 3: Scale (10000+ users)
- Auto-scaling backend
- Database read replicas
- CDN for frontend
- Distributed vector search
- Full observability stack

---

**Document Version:** 1.0  
**Last Updated:** 2026-05-16  
**Status:** Planning Phase