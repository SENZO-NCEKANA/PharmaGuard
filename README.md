# 🏥 Pharmaceutical Similarity Detection & Post-Market Surveillance Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green.svg)](https://fastapi.tiangolo.com/)

An AI-powered pharmaceutical intelligence platform for detecting similarities in medicine names, packaging, and labels to support regulatory compliance, counterfeit detection, and patient safety in South Africa.

---

## 🎯 Project Overview

This platform helps pharmaceutical companies, regulators (SAHPRA), and healthcare providers identify potentially confusing or counterfeit medicines by analyzing:

- **Medicine/Product Names** - Phonetic, fuzzy, and semantic similarity
- **Pharmaceutical Packaging** - Visual similarity using computer vision
- **Labels & Typography** - OCR extraction and layout analysis
- **Color Schemes & Branding** - Color palette matching
- **Risk Assessment** - Multi-dimensional risk scoring with explainability

### Key Features

✅ **Name Similarity Detection** - LASA (Look-Alike Sound-Alike) risk analysis
✅ **Packaging Similarity Detection** - Computer vision-based comparison
✅ **OCR Label Extraction** - Automated field extraction from packaging
✅ **AI-Powered Text Analysis** - OpenAI GPT integration for pharmaceutical analysis
✅ **Risk Scoring Engine** - Explainable AI-driven risk assessment
✅ **Post-Market Surveillance** - Field reporting and counterfeit detection
✅ **SAHPRA Compliance** - Aligned with South African regulations
✅ **Audit Trail** - Complete logging for regulatory requirements

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Client Layer                             │
│  Web Dashboard  │  Mobile App  │  API Clients               │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                            │
│  Name Analysis  │  Packaging Analysis  │  Risk Engine       │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│                    AI/ML Layer                               │
│  OCR Engine  │  Vision Models  │  NLP Models  │  Vectors   │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                                │
│  PostgreSQL  │  FAISS/Qdrant  │  Azure Blob Storage        │
└─────────────────────────────────────────────────────────────┘
```

See [ARCHITECTURE_PLAN.md](./ARCHITECTURE_PLAN.md) for detailed architecture documentation.

---

## 📁 Project Structure

```
/
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Configuration & security
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   ├── ocr/            # OCR module
│   │   ├── vision/         # Computer vision
│   │   ├── nlp/            # NLP & text processing
│   │   ├── risk/           # Risk assessment
│   │   ├── db/             # Database configuration
│   │   └── utils/          # Utilities
│   ├── tests/              # Backend tests
│   └── requirements.txt    # Python dependencies
│
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/           # Next.js App Router
│   │   ├── components/    # React components
│   │   ├── lib/           # Utilities
│   │   ├── hooks/         # Custom hooks
│   │   └── types/         # TypeScript types
│   └── package.json       # Node dependencies
│
├── docker/                # Docker configurations
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── docker-compose.yml
│
├── tests/                 # Integration & E2E tests
│   ├── backend/
│   └── frontend/
│
├── .github/               # GitHub Actions workflows
│   └── workflows/
│
├── docs/                  # Documentation
│   ├── api/
│   ├── deployment/
│   └── compliance/
│
├── ARCHITECTURE_PLAN.md   # Architecture documentation
├── IMPLEMENTATION_PLAN.md # Implementation roadmap
├── TECH_STACK.md         # Technology stack details
└── README.md             # This file
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 15+
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/your-org/healthcare-ai.git
cd healthcare-ai
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Start the backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: http://localhost:8000  
API Documentation: http://localhost:8000/docs

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment variables
cp .env.local.example .env.local
# Edit .env.local with your configuration

# Start the development server
npm run dev
```

Frontend will be available at: http://localhost:3000

### 4. Docker Setup (Alternative)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/unit/test_services/test_name_similarity.py

# Run integration tests
pytest tests/integration/
```

### Frontend Tests

```bash
cd frontend

# Run unit tests
npm test

# Run E2E tests
npm run test:e2e

# Run with coverage
npm run test:coverage
```

---

## 📚 API Documentation

### Core Endpoints

#### OpenAI-Powered Analysis

**Text Analysis**
```http
POST /api/v1/analysis/analyze-text
Content-Type: application/json

{
  "text": "Paracetamol 500mg tablets for pain relief",
  "analysis_type": "general"
}
```

**Entity Extraction**
```http
POST /api/v1/analysis/extract-entities
Content-Type: application/json

{
  "text": "Ibuprofen 400mg by MediPharm"
}
```

**Product Comparison**
```http
POST /api/v1/analysis/compare-products
Content-Type: application/json

{
  "product1_name": "Panadol",
  "product1_description": "Paracetamol 500mg tablets",
  "product2_name": "Panado",
  "product2_description": "Paracetamol 500mg for headache"
}
```

**Similarity Detection**
```http
POST /api/v1/analysis/detect-similarity
Content-Type: application/json

{
  "product_name": "NewMed",
  "product_description": "Paracetamol 500mg",
  "existing_products": [
    {"name": "Panadol", "description": "Paracetamol 500mg tablets"}
  ]
}
```

See [OpenAI Integration Guide](./docs/OPENAI_INTEGRATION.md) for detailed documentation.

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
location: "Johannesburg, Gauteng"
notes: "Suspected counterfeit"
```

See full API documentation at `/docs` when running the backend.

---

## 🔧 Configuration

### Backend Environment Variables

```bash
# Application
APP_NAME="Pharma Similarity Platform"
ENVIRONMENT="development"

# Database
DATABASE_URL="postgresql://user:pass@localhost:5432/pharma_db"

# Security
SECRET_KEY="your-secret-key"
JWT_SECRET_KEY="your-jwt-secret"

# Storage
AZURE_STORAGE_CONNECTION_STRING="..."

# AI Models
USE_GPU=true
MODEL_CACHE_DIR="/app/models"

# OpenAI Configuration
OPENAI_API_KEY="sk-your-api-key-here"
OPENAI_MODEL="gpt-4"
OPENAI_MAX_TOKENS=2000
OPENAI_TEMPERATURE=0.7
```

### Frontend Environment Variables

```bash
NEXT_PUBLIC_API_URL="http://localhost:8000"
NEXT_PUBLIC_APP_NAME="Pharma Similarity Platform"
```

---

## 🤖 AI Models

### OpenAI GPT Integration
- **Primary Model:** GPT-4
- **Fallback:** GPT-3.5-turbo
- **Use Cases:**
  - Pharmaceutical text analysis
  - Entity extraction (drugs, dosages, manufacturers)
  - Product comparison and similarity detection
  - Classification and risk assessment
- **Documentation:** [OpenAI Integration Guide](./docs/OPENAI_INTEGRATION.md)

### OCR
- **Primary:** PaddleOCR
- **Fallback:** Tesseract
- **Languages:** English, Afrikaans

### Computer Vision
- **CLIP:** Multimodal embeddings
- **Vision Transformer (ViT):** Image features
- **ResNet50:** Fallback feature extraction

### NLP
- **Sentence Transformers:** Text embeddings
- **BioBERT:** Medical domain understanding
- **Phonetic Algorithms:** Soundex, Metaphone

### Vector Search
- **MVP:** FAISS (Facebook AI Similarity Search)
- **Production:** Qdrant or Pinecone

---

## 🔒 Security

### Authentication
- JWT-based authentication
- Bcrypt password hashing
- Role-based access control (RBAC)

### Data Protection
- Encryption at rest (Azure Blob Storage)
- Encryption in transit (HTTPS/TLS)
- POPIA compliance measures
- Audit logging

### API Security
- Rate limiting
- CORS configuration
- Input validation
- SQL injection prevention
- XSS protection

---

## 📊 Monitoring & Logging

### Application Monitoring
- Sentry for error tracking
- Azure Application Insights
- Custom metrics and dashboards

### Logging
- Structured JSON logging
- Correlation IDs for request tracing
- Separate audit trail logs
- Log aggregation with Azure Monitor

---

## 🌍 Deployment

### Azure Deployment (Recommended)

```bash
# Build Docker images
docker build -f docker/Dockerfile.backend -t pharma-backend .
docker build -f docker/Dockerfile.frontend -t pharma-frontend .

# Push to Azure Container Registry
az acr login --name yourregistry
docker tag pharma-backend yourregistry.azurecr.io/pharma-backend:latest
docker push yourregistry.azurecr.io/pharma-backend:latest

# Deploy to Azure App Service
az webapp create --resource-group pharma-rg --plan pharma-plan --name pharma-backend --deployment-container-image-name yourregistry.azurecr.io/pharma-backend:latest
```

See [docs/deployment/](./docs/deployment/) for detailed deployment guides.

---

## 🧩 Technology Stack

### Backend
- **Framework:** FastAPI 0.110+
- **Language:** Python 3.12
- **Database:** PostgreSQL 15+
- **ORM:** SQLAlchemy 2.0
- **Vector DB:** FAISS / Qdrant
- **Storage:** Azure Blob Storage

### Frontend
- **Framework:** Next.js 14
- **Language:** TypeScript 5+
- **Styling:** Tailwind CSS
- **UI Components:** shadcn/ui
- **State Management:** React Query + Zustand

### AI/ML
- **Deep Learning:** PyTorch 2.2+
- **Vision:** OpenCLIP, timm
- **NLP:** Transformers, Sentence Transformers
- **OCR:** PaddleOCR, Tesseract

See [TECH_STACK.md](./TECH_STACK.md) for complete technology details.

---

## 📈 Roadmap

### Phase 1: MVP (Weeks 1-16) ✅
- [x] Project setup and infrastructure
- [x] Core backend API
- [x] OCR module
- [x] NLP similarity detection
- [x] Vision similarity detection
- [x] Risk assessment engine
- [x] Web dashboard
- [x] Basic authentication

### Phase 2: Enhancement (Weeks 17-24)
- [ ] Mobile app (Flutter)
- [ ] Advanced analytics
- [ ] Real-time monitoring
- [ ] Multi-language support
- [ ] SAHPRA API integration

### Phase 3: Scale (Weeks 25+)
- [ ] Pharmacy system integration
- [ ] Automated alert system
- [ ] Predictive analytics
- [ ] LLM-powered summaries
- [ ] Geographic heatmaps

See [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) for detailed roadmap.

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Quality Standards
- All code must pass linting (ruff, black, prettier)
- Type hints required for Python
- Minimum 80% test coverage
- All PRs require code review

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🏛️ Regulatory Compliance

### SAHPRA Alignment
This platform is designed to support compliance with:
- SAHPRA Proprietary Names Guidelines
- SAHPRA Labelling Guidelines
- WHO INN Naming Policies
- Medicines and Related Substances Act

**Important:** This system is a decision-support tool and does NOT replace official regulatory review.

### POPIA Compliance
The platform implements:
- Data encryption and protection
- Access controls and audit trails
- User consent management
- Right to deletion
- Data retention policies

---

## 📞 Support

### Documentation
- [Architecture Plan](./ARCHITECTURE_PLAN.md)
- [Implementation Plan](./IMPLEMENTATION_PLAN.md)
- [Technology Stack](./TECH_STACK.md)
- [OpenAI Integration Guide](./docs/OPENAI_INTEGRATION.md)
- [API Documentation](http://localhost:8000/docs)

### Contact
- **Email:** support@pharma-platform.co.za
- **Issues:** [GitHub Issues](https://github.com/your-org/healthcare-ai/issues)
- **Discussions:** [GitHub Discussions](https://github.com/your-org/healthcare-ai/discussions)

---

## 🙏 Acknowledgments

- SAHPRA for regulatory guidance
- WHO for INN naming principles
- Open-source AI/ML community
- South African pharmaceutical industry

---

## ⚠️ Disclaimer

This platform is designed as a decision-support tool for pharmaceutical similarity detection. It should be used in conjunction with, not as a replacement for, professional regulatory review and human expertise. The developers and operators of this platform are not responsible for regulatory decisions made based on its outputs.

---

**Version:** 1.0.0  
**Last Updated:** 2026-05-16  
**Status:** Planning Phase  
**Region:** South Africa  
**Regulator:** SAHPRA

---

Made with ❤️ for pharmaceutical safety in South Africa