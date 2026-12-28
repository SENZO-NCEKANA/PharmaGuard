# Pharmaceutical Similarity Detection Platform - Architecture Plan

> **This plan was written in May 2026, before the build.** It describes things that were never built, such as login, a mobile app and Azure storage. The [README](../../README.md) describes the app as it is.

**Version:** 1.0  
**Region:** South Africa  
**Regulator:** SAHPRA  
**Stack:** Python + FastAPI + PyTorch + Next.js

---

## 1. System Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        WEB[Web Dashboard]
        MOBILE[Mobile App]
        API_CLIENT[API Clients]
    end

    subgraph "API Gateway"
        FASTAPI[FastAPI Server]
        AUTH[JWT Auth]
        RATE[Rate Limiter]
    end

    subgraph "Core Services"
        NAME_SVC[Name Similarity Service]
        PKG_SVC[Packaging Similarity Service]
        RISK_SVC[Risk Engine Service]
        SURV_SVC[Surveillance Service]
    end

    subgraph "AI/ML Layer"
        OCR[OCR Engine]
        VISION[Vision Models]
        NLP[NLP Models]
        VECTOR[Vector Search]
    end

    subgraph "Data Layer"
        POSTGRES[(PostgreSQL)]
        FAISS[(FAISS/Qdrant)]
        S3[Object Storage]
    end

    WEB --> FASTAPI
    MOBILE --> FASTAPI
    API_CLIENT --> FASTAPI
    
    FASTAPI --> AUTH
    FASTAPI --> RATE
    
    FASTAPI --> NAME_SVC
    FASTAPI --> PKG_SVC
    FASTAPI --> RISK_SVC
    FASTAPI --> SURV_SVC
    
    NAME_SVC --> NLP
    PKG_SVC --> VISION
    PKG_SVC --> OCR
    RISK_SVC --> NLP
    RISK_SVC --> VISION
    
    NLP --> VECTOR
    VISION --> VECTOR
    
    NAME_SVC --> POSTGRES
    PKG_SVC --> POSTGRES
    RISK_SVC --> POSTGRES
    SURV_SVC --> POSTGRES
    
    VISION --> S3
    OCR --> S3
```

---

## 2. Detailed Directory Structure

### Backend Structure (`/backend`)

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI application entry point
│   │
│   ├── api/                         # API layer
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── router.py            # Main v1 router
│   │   │   ├── deps.py              # Dependencies (auth, db session)
│   │   │   └── endpoints/
│   │   │       ├── __init__.py
│   │   │       ├── name_analysis.py      # POST /analyze-name
│   │   │       ├── packaging_analysis.py # POST /analyze-packaging
│   │   │       ├── surveillance.py       # POST /surveillance/report
│   │   │       ├── products.py           # CRUD for products
│   │   │       ├── reports.py            # GET /reports
│   │   │       └── health.py             # GET /health
│   │
│   ├── core/                        # Core configuration
│   │   ├── __init__.py
│   │   ├── config.py                # Settings (Pydantic BaseSettings)
│   │   ├── security.py              # JWT, password hashing, RBAC
│   │   ├── logging.py               # Structured logging setup
│   │   └── exceptions.py            # Custom exceptions
│   │
│   ├── models/                      # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── base.py                  # Base model class
│   │   ├── product.py               # Product model
│   │   ├── packaging.py             # PackagingImage model
│   │   ├── similarity.py            # SimilarityResult model
│   │   ├── surveillance.py          # SurveillanceReport model
│   │   └── user.py                  # User model
│   │
│   ├── schemas/                     # Pydantic schemas (API contracts)
│   │   ├── __init__.py
│   │   ├── product.py               # ProductCreate, ProductResponse
│   │   ├── packaging.py             # PackagingAnalysisRequest/Response
│   │   ├── similarity.py            # SimilarityMatch schema
│   │   ├── surveillance.py          # SurveillanceReportCreate
│   │   └── api_responses.py         # Standard API response wrappers
│   │
│   ├── services/                    # Business logic layer
│   │   ├── __init__.py
│   │   ├── name_similarity.py       # Name similarity orchestration
│   │   ├── packaging_similarity.py  # Packaging similarity orchestration
│   │   ├── risk_engine.py           # Risk scoring orchestration
│   │   └── vector_search.py         # Vector DB operations (FAISS/Qdrant)
│   │
│   ├── ocr/                         # OCR module
│   │   ├── __init__.py
│   │   ├── paddle_ocr.py            # PaddleOCR implementation
│   │   ├── tesseract_fallback.py    # Tesseract fallback
│   │   ├── label_extractor.py       # Extract structured fields
│   │   └── preprocessing.py         # Image preprocessing for OCR
│   │
│   ├── vision/                      # Computer vision module
│   │   ├── __init__.py
│   │   ├── clip_embeddings.py       # CLIP model for embeddings
│   │   ├── vit_embeddings.py        # Vision Transformer embeddings
│   │   ├── color_analysis.py        # Color palette extraction
│   │   ├── layout_analysis.py       # Layout similarity detection
│   │   └── preprocessing.py         # Image normalization
│   │
│   ├── nlp/                         # NLP module
│   │   ├── __init__.py
│   │   ├── name_embeddings.py       # Transformer embeddings for names
│   │   ├── phonetic_analysis.py     # Soundex, Metaphone
│   │   ├── fuzzy_matching.py        # Levenshtein, Jaro-Winkler
│   │   ├── semantic_similarity.py   # BioBERT similarity
│   │   └── inn_checker.py           # INN stem conflict detection
│   │
│   ├── risk/                        # Risk assessment module
│   │   ├── __init__.py
│   │   ├── counterfeit_detector.py  # Counterfeit risk scoring
│   │   ├── lasa_analyzer.py         # LASA risk analysis
│   │   ├── trademark_checker.py     # Trademark conflict detection
│   │   ├── regulatory_scorer.py     # SAHPRA compliance scoring
│   │   └── explainability.py        # Generate explanations
│   │
│   ├── db/                          # Database configuration
│   │   ├── __init__.py
│   │   ├── base.py                  # Base class imports
│   │   ├── session.py               # Database session management
│   │   └── migrations/              # Alembic migrations
│   │       └── versions/
│   │
│   └── utils/                       # Utility functions
│       ├── __init__.py
│       ├── image_utils.py           # Image processing utilities
│       ├── text_utils.py            # Text processing utilities
│       ├── validators.py            # Input validators
│       └── sahpra_compliance.py     # SAHPRA-specific utilities
│
├── tests/                           # Backend tests
│   ├── __init__.py
│   ├── conftest.py                  # Pytest fixtures
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── requirements.txt                 # Python dependencies
├── requirements-dev.txt             # Development dependencies
├── pyproject.toml                   # Project metadata, tool configs
├── .env.example                     # Environment variables template
├── alembic.ini                      # Alembic configuration
└── README.md                        # Backend documentation
```

### Frontend Structure (`/frontend`)

```
frontend/
├── src/
│   ├── app/                         # Next.js App Router
│   │   ├── layout.tsx               # Root layout
│   │   ├── page.tsx                 # Home page
│   │   ├── dashboard/
│   │   │   ├── page.tsx             # Dashboard overview
│   │   │   └── layout.tsx
│   │   ├── analysis/
│   │   │   ├── name/
│   │   │   │   └── page.tsx         # Name analysis interface
│   │   │   └── packaging/
│   │   │       └── page.tsx         # Packaging analysis interface
│   │   ├── surveillance/
│   │   │   ├── page.tsx             # Surveillance reports
│   │   │   └── report/
│   │   │       └── page.tsx         # Submit report
│   │   ├── products/
│   │   │   ├── page.tsx             # Product listing
│   │   │   └── [id]/
│   │   │       └── page.tsx         # Product detail
│   │   └── reports/
│   │       └── page.tsx             # Analysis reports
│   │
│   ├── components/                  # React components
│   │   ├── ui/                      # shadcn/ui components
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── dialog.tsx
│   │   │   └── ...
│   │   ├── charts/                  # Chart components
│   │   │   ├── similarity-heatmap.tsx
│   │   │   ├── risk-gauge.tsx
│   │   │   └── timeline-chart.tsx
│   │   ├── comparison/              # Comparison components
│   │   │   ├── side-by-side-viewer.tsx
│   │   │   ├── packaging-comparison.tsx
│   │   │   └── name-comparison.tsx
│   │   ├── layout/
│   │   │   ├── header.tsx
│   │   │   ├── sidebar.tsx
│   │   │   └── footer.tsx
│   │   └── forms/
│   │       ├── name-analysis-form.tsx
│   │       └── packaging-upload-form.tsx
│   │
│   ├── lib/                         # Utility libraries
│   │   ├── api-client.ts            # API client (fetch wrapper)
│   │   ├── utils.ts                 # General utilities
│   │   └── constants.ts             # App constants
│   │
│   ├── hooks/                       # Custom React hooks
│   │   ├── use-api.ts               # API call hook
│   │   ├── use-auth.ts              # Authentication hook
│   │   └── use-toast.ts             # Toast notifications
│   │
│   └── types/                       # TypeScript types
│       ├── api.ts                   # API response types
│       ├── product.ts               # Product types
│       └── analysis.ts              # Analysis types
│
├── public/                          # Static assets
│   ├── images/
│   └── icons/
│
├── package.json
├── package-lock.json
├── next.config.js                   # Next.js configuration
├── tsconfig.json                    # TypeScript configuration
├── tailwind.config.js               # Tailwind CSS configuration
├── postcss.config.js
├── .env.local.example
└── README.md
```

### Docker Structure (`/docker`)

```
docker/
├── Dockerfile.backend               # Backend container
├── Dockerfile.frontend              # Frontend container
├── docker-compose.yml               # Development environment
├── docker-compose.prod.yml          # Production environment
├── .dockerignore                    # Docker ignore patterns
└── nginx/
    └── nginx.conf                   # Nginx configuration (if needed)
```

### Tests Structure (`/tests`)

```
tests/
├── backend/
│   ├── __init__.py
│   ├── conftest.py                  # Pytest fixtures
│   ├── unit/
│   │   ├── test_services/
│   │   │   ├── test_name_similarity.py
│   │   │   └── test_packaging_similarity.py
│   │   ├── test_ocr/
│   │   │   └── test_paddle_ocr.py
│   │   ├── test_vision/
│   │   │   └── test_clip_embeddings.py
│   │   ├── test_nlp/
│   │   │   ├── test_phonetic_analysis.py
│   │   │   └── test_fuzzy_matching.py
│   │   └── test_risk/
│   │       └── test_lasa_analyzer.py
│   ├── integration/
│   │   ├── test_api/
│   │   │   ├── test_name_analysis_endpoint.py
│   │   │   └── test_packaging_analysis_endpoint.py
│   │   └── test_db/
│   │       └── test_product_crud.py
│   └── e2e/
│       └── test_full_analysis_flow.py
│
├── frontend/
│   ├── unit/
│   │   └── components/
│   ├── integration/
│   └── e2e/
│       └── analysis.spec.ts
│
└── pytest.ini                       # Pytest configuration
```

### GitHub Workflows (`/.github/workflows`)

```
.github/
├── workflows/
│   ├── ci-backend.yml               # Backend CI (lint, test)
│   ├── ci-frontend.yml              # Frontend CI (lint, test, build)
│   ├── deploy-staging.yml           # Deploy to staging
│   ├── deploy-production.yml        # Deploy to production
│   └── security-scan.yml            # Security vulnerability scanning
│
├── ISSUE_TEMPLATE/
│   ├── bug_report.md
│   ├── feature_request.md
│   └── regulatory_concern.md
│
└── PULL_REQUEST_TEMPLATE.md
```

---

## 3. Data Flow Diagrams

### Name Similarity Analysis Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant NameService
    participant NLP
    participant VectorDB
    participant RiskEngine
    
    Client->>API: POST /api/v1/analyze-name
    API->>NameService: analyze_name(name)
    NameService->>NLP: generate_embeddings(name)
    NLP-->>NameService: embeddings
    NameService->>NLP: phonetic_analysis(name)
    NLP-->>NameService: phonetic_codes
    NameService->>VectorDB: search_similar(embeddings)
    VectorDB-->>NameService: similar_products
    NameService->>RiskEngine: calculate_risk(matches)
    RiskEngine-->>NameService: risk_scores
    NameService-->>API: analysis_results
    API-->>Client: JSON response
```

### Packaging Similarity Analysis Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant PackagingService
    participant OCR
    participant Vision
    participant VectorDB
    participant RiskEngine
    
    Client->>API: POST /api/v1/analyze-packaging (image)
    API->>PackagingService: analyze_packaging(image)
    PackagingService->>OCR: extract_text(image)
    OCR-->>PackagingService: extracted_fields
    PackagingService->>Vision: generate_embeddings(image)
    Vision-->>PackagingService: image_embeddings
    PackagingService->>Vision: analyze_colors(image)
    Vision-->>PackagingService: color_palette
    PackagingService->>VectorDB: search_similar(embeddings)
    VectorDB-->>PackagingService: similar_packaging
    PackagingService->>RiskEngine: calculate_risk(matches)
    RiskEngine-->>PackagingService: risk_scores
    PackagingService-->>API: analysis_results
    API-->>Client: JSON response
```

---

## 4. Technology Stack Details

### Backend Technologies

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | FastAPI 0.110+ | High-performance async API |
| Language | Python 3.12 | Core language |
| ORM | SQLAlchemy 2.0 | Database ORM |
| Migration | Alembic | Database migrations |
| Validation | Pydantic v2 | Data validation |
| Auth | python-jose, passlib | JWT authentication |
| OCR | PaddleOCR | Primary OCR engine |
| OCR Fallback | Tesseract | Backup OCR |
| Vision | OpenCLIP, timm | Image embeddings |
| NLP | transformers, sentence-transformers | Text embeddings |
| Fuzzy Match | python-Levenshtein, jellyfish | String similarity |
| Vector DB | FAISS (MVP), Qdrant (prod) | Similarity search |
| Database | PostgreSQL 15+ | Primary database |
| Storage | S3-compatible | Image storage |
| Testing | pytest, pytest-asyncio | Testing framework |
| Linting | ruff, black | Code quality |
| Type Checking | mypy | Static type checking |

### Frontend Technologies

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | Next.js 14+ | React framework |
| Language | TypeScript 5+ | Type-safe JavaScript |
| Styling | Tailwind CSS | Utility-first CSS |
| UI Components | shadcn/ui | Component library |
| Charts | Recharts | Data visualization |
| State | React Query | Server state management |
| Forms | React Hook Form | Form handling |
| Validation | Zod | Schema validation |
| HTTP Client | Fetch API | API communication |

### DevOps Technologies

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Containerization | Docker | Application containers |
| Orchestration | Docker Compose | Local development |
| CI/CD | GitHub Actions | Automation |
| Cloud | Azure South Africa | Hosting |
| Monitoring | (TBD) | Application monitoring |
| Logging | (TBD) | Centralized logging |

---

## 5. Database Schema

### Core Tables

```sql
-- Products table
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_name VARCHAR(255) NOT NULL,
    manufacturer VARCHAR(255),
    active_ingredient VARCHAR(255),
    strength VARCHAR(100),
    schedule VARCHAR(50),
    registration_number VARCHAR(100) UNIQUE,
    sahpra_approved BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Packaging images table
CREATE TABLE packaging_images (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID REFERENCES products(id),
    image_url TEXT NOT NULL,
    embedding_vector VECTOR(512),  -- pgvector extension
    color_palette JSONB,
    ocr_data JSONB,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Similarity results table
CREATE TABLE similarity_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_product_id UUID REFERENCES products(id),
    matched_product_id UUID REFERENCES products(id),
    similarity_score FLOAT,
    similarity_type VARCHAR(50),  -- 'name', 'packaging', 'combined'
    risk_level VARCHAR(20),  -- 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'
    risk_details JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Surveillance reports table
CREATE TABLE surveillance_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    reporter_id UUID REFERENCES users(id),
    location VARCHAR(255),
    image_url TEXT,
    detected_product_id UUID REFERENCES products(id),
    detected_risk VARCHAR(20),
    risk_details JSONB,
    status VARCHAR(50) DEFAULT 'pending',  -- 'pending', 'reviewed', 'confirmed', 'false_positive'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'user',  -- 'user', 'analyst', 'admin'
    organization VARCHAR(255),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 6. API Endpoints

### Name Analysis

```
POST /api/v1/analyze-name
Request:
{
  "name": "PainBloc",
  "active_ingredient": "Paracetamol",  // optional
  "manufacturer": "PharmaCo"  // optional
}

Response:
{
  "query": "PainBloc",
  "matches": [
    {
      "product_id": "uuid",
      "product_name": "PainBlock",
      "similarity_score": 0.92,
      "similarity_breakdown": {
        "exact_match": false,
        "fuzzy_score": 0.95,
        "phonetic_score": 0.98,
        "semantic_score": 0.85
      },
      "risk_level": "HIGH",
      "risk_reasons": [
        "92% phonetic overlap",
        "Same therapeutic category",
        "Similar packaging colors"
      ]
    }
  ],
  "overall_risk": "HIGH",
  "sahpra_flags": ["potential_confusion", "lasa_risk"]
}
```

### Packaging Analysis

```
POST /api/v1/analyze-packaging
Content-Type: multipart/form-data

Request:
- image: file upload
- product_name: string (optional)

Response:
{
  "ocr_results": {
    "product_name": "PainBloc",
    "active_ingredient": "Paracetamol 500mg",
    "batch_number": "LOT12345",
    "expiry_date": "2026-12-31",
    "registration_number": "A12/3.4/5678"
  },
  "similar_products": [
    {
      "product_id": "uuid",
      "product_name": "PainBlock",
      "similarity_score": 0.88,
      "visual_similarity": {
        "color_match": 0.92,
        "layout_match": 0.85,
        "typography_match": 0.87
      },
      "risk_level": "HIGH",
      "comparison_image_url": "https://..."
    }
  ],
  "risk_assessment": {
    "counterfeit_risk": "MEDIUM",
    "confusion_risk": "HIGH",
    "regulatory_risk": "MEDIUM"
  }
}
```

### Surveillance Report

```
POST /api/v1/surveillance/report
Content-Type: multipart/form-data

Request:
- image: file upload
- location: string
- notes: string (optional)

Response:
{
  "report_id": "uuid",
  "status": "pending",
  "detected_risks": ["counterfeit_suspected"],
  "message": "Report submitted successfully"
}
```

---

## 7. Security Architecture

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Auth
    participant DB
    
    Client->>API: POST /auth/login (credentials)
    API->>Auth: validate_credentials()
    Auth->>DB: query user
    DB-->>Auth: user data
    Auth->>Auth: verify_password()
    Auth->>Auth: create_jwt_token()
    Auth-->>API: access_token
    API-->>Client: {access_token, refresh_token}
    
    Note over Client,API: Subsequent requests
    Client->>API: GET /api/v1/products (Bearer token)
    API->>Auth: verify_token()
    Auth-->>API: user_id, role
    API->>API: check_permissions()
    API-->>Client: response
```

### Security Features

1. **Authentication**
   - JWT-based authentication
   - Refresh token rotation
   - Password hashing (bcrypt)

2. **Authorization**
   - Role-based access control (RBAC)
   - Resource-level permissions
   - API key support for integrations

3. **Data Protection**
   - Encrypted image storage
   - Signed URLs for image access
   - POPIA compliance measures

4. **Audit Logging**
   - All API requests logged
   - User actions tracked
   - Regulatory audit trail

---

## 8. Deployment Architecture

### Azure South Africa Deployment

```mermaid
graph TB
    subgraph "Azure Front Door"
        AFD[Azure Front Door]
    end
    
    subgraph "App Services"
        BACKEND[Backend App Service]
        FRONTEND[Frontend App Service]
    end
    
    subgraph "Data Services"
        POSTGRES[(Azure PostgreSQL)]
        BLOB[Azure Blob Storage]
        REDIS[Azure Cache for Redis]
    end
    
    subgraph "AI Services"
        GPU[GPU VM for Models]
        VECTOR[Qdrant Cloud]
    end
    
    AFD --> FRONTEND
    AFD --> BACKEND
    BACKEND --> POSTGRES
    BACKEND --> BLOB
    BACKEND --> REDIS
    BACKEND --> GPU
    BACKEND --> VECTOR
```

---

## 9. Performance Targets

| Operation | Target | Notes |
|-----------|--------|-------|
| Name analysis | < 1 second | Including DB lookup |
| Packaging OCR | < 5 seconds | PaddleOCR processing |
| Packaging similarity | < 3 seconds | Including vector search |
| Vector search | < 500ms | FAISS/Qdrant query |
| API response time | < 2 seconds | 95th percentile |
| Concurrent users | 100+ | MVP target |
| Image upload | < 10MB | Max file size |

---

## 10. Compliance & Regulatory

### SAHPRA Alignment

1. **Naming Guidelines**
   - INN stem checking
   - Proprietary name validation
   - LASA risk assessment

2. **Labeling Requirements**
   - Required field extraction
   - Schedule verification
   - Registration number validation

3. **Audit Requirements**
   - Complete audit trail
   - User action logging
   - Decision explainability

### POPIA Compliance

1. **Data Protection**
   - Encrypted storage
   - Access controls
   - Data retention policies

2. **User Rights**
   - Data access requests
   - Data deletion
   - Consent management

---

## 11. Development Workflow

### Git Workflow

```
main (production)
  ↑
develop (staging)
  ↑
feature/* (feature branches)
```

### CI/CD Pipeline

1. **On Pull Request**
   - Lint code (ruff, black)
   - Run type checks (mypy)
   - Run unit tests
   - Run integration tests
   - Security scan

2. **On Merge to Develop**
   - Build Docker images
   - Deploy to staging
   - Run E2E tests

3. **On Merge to Main**
   - Build production images
   - Deploy to production
   - Run smoke tests
   - Notify team

---

## 12. Monitoring & Observability

### Metrics to Track

1. **Application Metrics**
   - API response times
   - Error rates
   - Request throughput

2. **AI Model Metrics**
   - Inference latency
   - Model accuracy
   - False positive rate

3. **Business Metrics**
   - Analysis requests per day
   - High-risk detections
   - User engagement

### Logging Strategy

- Structured JSON logging
- Correlation IDs for request tracing
- Separate logs for audit trail
- Log aggregation (Azure Monitor or similar)

---

## 13. Future Enhancements

### Phase 2 Features

1. **Advanced AI**
   - Multimodal RAG
   - LLM-generated summaries
   - Predictive analytics

2. **Integration**
   - SAHPRA API integration
   - Pharmacy system integration
   - Mobile app for field agents

3. **Analytics**
   - Geographic heatmaps
   - Trend analysis
   - Predictive risk modeling

4. **Automation**
   - Automated report generation
   - Scheduled surveillance scans
   - Alert notifications

---

## 14. Development Priorities

### MVP Must-Haves

1. ✅ Name similarity detection
2. ✅ Packaging similarity detection
3. ✅ OCR extraction
4. ✅ Risk scoring
5. ✅ Web dashboard
6. ✅ Basic authentication
7. ✅ Image upload

### MVP Nice-to-Haves

- Mobile app
- Advanced analytics
- Real-time monitoring
- Multi-language support

---

## 15. Success Criteria

### Technical Success

- 95% API uptime
- < 3 second response times
- 90%+ OCR accuracy
- Scalable to 1M embeddings

### Business Success

- Detect 80%+ of high-risk similarities
- < 5% false positive rate
- Positive user feedback
- SAHPRA validation

---

**Document Version:** 1.0  
**Last Updated:** 2026-05-16  
**Status:** Planning Phase