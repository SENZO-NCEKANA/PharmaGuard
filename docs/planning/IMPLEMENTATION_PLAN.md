# Pharmaceutical Similarity Detection Platform - Implementation Plan

> **This plan was written in May 2026, before the build.** It describes things that were never built, such as login, a mobile app and Azure storage. The [README](../../README.md) describes the app as it is.

**Project:** Healthcare AI - Pharmaceutical Similarity Detection  
**Version:** 1.0  
**Target Region:** South Africa (SAHPRA)  
**Estimated Timeline:** 12-16 weeks (MVP)

---

## Phase 1: Project Setup & Infrastructure (Week 1-2)

### 1.1 Repository Structure Setup

**Tasks:**
- [ ] Create all backend directories and module structure
- [ ] Create frontend Next.js application structure
- [ ] Set up Docker configuration files
- [ ] Create test directory structure
- [ ] Set up GitHub workflows for CI/CD
- [ ] Create documentation structure

**Deliverables:**
- Complete directory structure as per ARCHITECTURE_PLAN.md
- Initial README.md with project overview
- .gitignore configured for Python, Node, Docker
- .env.example templates for backend and frontend

**Dependencies:**
- None (starting point)

**Estimated Time:** 2-3 days

---

### 1.2 Development Environment Setup

**Tasks:**
- [ ] Configure Python virtual environment
- [ ] Install core Python dependencies (FastAPI, SQLAlchemy, etc.)
- [ ] Set up Next.js with TypeScript
- [ ] Configure Docker Compose for local development
- [ ] Set up PostgreSQL database container
- [ ] Configure Redis for caching (optional for MVP)

**Deliverables:**
- Working local development environment
- Docker Compose configuration
- requirements.txt and package.json with all dependencies
- Database initialization scripts

**Dependencies:**
- 1.1 Repository Structure Setup

**Estimated Time:** 2-3 days

---

### 1.3 CI/CD Pipeline Setup

**Tasks:**
- [ ] Create GitHub Actions workflow for backend testing
- [ ] Create GitHub Actions workflow for frontend testing
- [ ] Set up linting and formatting checks (ruff, black, prettier)
- [ ] Configure security scanning (Dependabot, Snyk)
- [ ] Set up staging deployment workflow
- [ ] Set up production deployment workflow

**Deliverables:**
- Automated CI/CD pipelines
- Code quality gates
- Security scanning enabled

**Dependencies:**
- 1.1 Repository Structure Setup

**Estimated Time:** 2-3 days

---

## Phase 2: Core Backend Infrastructure (Week 3-4)

### 2.1 Database Models & Migrations

**Tasks:**
- [ ] Create SQLAlchemy base model
- [ ] Implement Product model
- [ ] Implement PackagingImage model
- [ ] Implement SimilarityResult model
- [ ] Implement SurveillanceReport model
- [ ] Implement User model with authentication
- [ ] Set up Alembic for migrations
- [ ] Create initial migration scripts
- [ ] Add database indexes for performance

**Deliverables:**
- Complete ORM models in `/backend/app/models/`
- Alembic migration scripts
- Database schema documentation

**Dependencies:**
- 1.2 Development Environment Setup

**Estimated Time:** 4-5 days

---

### 2.2 Core Configuration & Security

**Tasks:**
- [ ] Implement settings management (Pydantic BaseSettings)
- [ ] Set up JWT authentication
- [ ] Implement password hashing
- [ ] Create RBAC (Role-Based Access Control)
- [ ] Set up structured logging
- [ ] Create custom exception handlers
- [ ] Implement CORS configuration
- [ ] Add rate limiting

**Deliverables:**
- `/backend/app/core/` module fully implemented
- Authentication system working
- Security middleware configured

**Dependencies:**
- 2.1 Database Models & Migrations

**Estimated Time:** 3-4 days

---

### 2.3 API Foundation

**Tasks:**
- [ ] Create FastAPI application entry point
- [ ] Set up API versioning (v1)
- [ ] Implement dependency injection for DB sessions
- [ ] Create Pydantic schemas for all models
- [ ] Implement health check endpoint
- [ ] Set up API documentation (Swagger/ReDoc)
- [ ] Create standard API response wrappers

**Deliverables:**
- Working FastAPI application
- API documentation accessible
- Standard response format established

**Dependencies:**
- 2.1 Database Models & Migrations
- 2.2 Core Configuration & Security

**Estimated Time:** 3-4 days

---

## Phase 3: OCR Module Implementation (Week 5)

### 3.1 OCR Engine Setup

**Tasks:**
- [ ] Install and configure PaddleOCR
- [ ] Implement PaddleOCR wrapper class
- [ ] Set up Tesseract as fallback
- [ ] Create image preprocessing pipeline
- [ ] Implement label field extraction logic
- [ ] Add support for English and Afrikaans
- [ ] Create OCR result validation

**Deliverables:**
- `/backend/app/ocr/` module fully implemented
- OCR accuracy testing results
- Support for pharmaceutical label formats

**Dependencies:**
- 2.3 API Foundation

**Estimated Time:** 5-6 days

---

### 3.2 OCR Testing & Optimization

**Tasks:**
- [ ] Create unit tests for OCR module
- [ ] Test with sample pharmaceutical labels
- [ ] Optimize preprocessing parameters
- [ ] Benchmark OCR performance
- [ ] Handle edge cases (rotated images, poor lighting)
- [ ] Document OCR accuracy metrics

**Deliverables:**
- Comprehensive test suite
- Performance benchmarks
- OCR optimization documentation

**Dependencies:**
- 3.1 OCR Engine Setup

**Estimated Time:** 2-3 days

---

## Phase 4: NLP Module Implementation (Week 6-7)

### 4.1 Name Similarity Engines

**Tasks:**
- [ ] Implement fuzzy matching (Levenshtein, Jaro-Winkler)
- [ ] Implement phonetic analysis (Soundex, Metaphone)
- [ ] Set up sentence transformers for embeddings
- [ ] Implement BioBERT for semantic similarity
- [ ] Create INN stem conflict checker
- [ ] Implement combined similarity scoring

**Deliverables:**
- `/backend/app/nlp/` module fully implemented
- Multiple similarity algorithms working
- Configurable similarity thresholds

**Dependencies:**
- 2.3 API Foundation

**Estimated Time:** 5-6 days

---

### 4.2 NLP Testing & Calibration

**Tasks:**
- [ ] Create test dataset of pharmaceutical names
- [ ] Test each similarity algorithm
- [ ] Calibrate similarity thresholds
- [ ] Test LASA detection accuracy
- [ ] Benchmark performance
- [ ] Create unit tests

**Deliverables:**
- Calibrated similarity thresholds
- Test suite for NLP module
- Performance benchmarks

**Dependencies:**
- 4.1 Name Similarity Engines

**Estimated Time:** 3-4 days

---

## Phase 5: Vision Module Implementation (Week 8-9)

### 5.1 Image Embedding Models

**Tasks:**
- [ ] Set up OpenCLIP model
- [ ] Implement Vision Transformer (ViT) embeddings
- [ ] Create image preprocessing pipeline
- [ ] Implement color palette extraction
- [ ] Implement layout analysis
- [ ] Create embedding generation service

**Deliverables:**
- `/backend/app/vision/` module fully implemented
- Image embedding generation working
- Color and layout analysis functional

**Dependencies:**
- 2.3 API Foundation

**Estimated Time:** 5-6 days

---

### 5.2 Vision Testing & Optimization

**Tasks:**
- [ ] Create test dataset of pharmaceutical packaging
- [ ] Test embedding quality
- [ ] Optimize image preprocessing
- [ ] Benchmark inference speed
- [ ] Test GPU acceleration
- [ ] Create unit tests

**Deliverables:**
- Optimized vision pipeline
- Test suite for vision module
- Performance benchmarks

**Dependencies:**
- 5.1 Image Embedding Models

**Estimated Time:** 3-4 days

---

## Phase 6: Vector Search Implementation (Week 10)

### 6.1 FAISS Integration

**Tasks:**
- [ ] Set up FAISS for vector storage
- [ ] Implement index creation
- [ ] Implement similarity search
- [ ] Create embedding storage service
- [ ] Implement batch indexing
- [ ] Add index persistence

**Deliverables:**
- `/backend/app/services/vector_search.py` implemented
- FAISS index working
- Fast similarity search functional

**Dependencies:**
- 4.1 Name Similarity Engines
- 5.1 Image Embedding Models

**Estimated Time:** 4-5 days

---

### 6.2 Vector Search Optimization

**Tasks:**
- [ ] Optimize index parameters
- [ ] Benchmark search performance
- [ ] Test with large datasets (100k+ embeddings)
- [ ] Implement index updates
- [ ] Create backup/restore functionality

**Deliverables:**
- Optimized vector search
- Performance benchmarks
- Scalability testing results

**Dependencies:**
- 6.1 FAISS Integration

**Estimated Time:** 2-3 days

---

## Phase 7: Risk Engine Implementation (Week 11)

### 7.1 Risk Scoring System

**Tasks:**
- [ ] Implement counterfeit risk detector
- [ ] Implement LASA risk analyzer
- [ ] Implement trademark conflict checker
- [ ] Implement SAHPRA regulatory scorer
- [ ] Create risk aggregation logic
- [ ] Implement explainability generator

**Deliverables:**
- `/backend/app/risk/` module fully implemented
- Multi-dimensional risk scoring
- Explainable risk assessments

**Dependencies:**
- 4.1 Name Similarity Engines
- 5.1 Image Embedding Models

**Estimated Time:** 5-6 days

---

### 7.2 Risk Engine Calibration

**Tasks:**
- [ ] Calibrate risk thresholds
- [ ] Test with known counterfeit cases
- [ ] Validate LASA detection
- [ ] Test explainability outputs
- [ ] Create unit tests

**Deliverables:**
- Calibrated risk scoring
- Test suite for risk module
- Validation report

**Dependencies:**
- 7.1 Risk Scoring System

**Estimated Time:** 2-3 days

---

## Phase 8: API Endpoints Implementation (Week 12)

### 8.1 Core API Endpoints

**Tasks:**
- [ ] Implement POST /api/v1/analyze-name
- [ ] Implement POST /api/v1/analyze-packaging
- [ ] Implement POST /api/v1/surveillance/report
- [ ] Implement GET /api/v1/products
- [ ] Implement GET /api/v1/products/{id}
- [ ] Implement GET /api/v1/reports
- [ ] Implement authentication endpoints

**Deliverables:**
- All core API endpoints functional
- API documentation complete
- Request/response validation working

**Dependencies:**
- 3.1 OCR Engine Setup
- 4.1 Name Similarity Engines
- 5.1 Image Embedding Models
- 6.1 FAISS Integration
- 7.1 Risk Scoring System

**Estimated Time:** 5-6 days

---

### 8.2 API Testing & Documentation

**Tasks:**
- [ ] Create integration tests for all endpoints
- [ ] Test error handling
- [ ] Test authentication/authorization
- [ ] Update API documentation
- [ ] Create Postman collection
- [ ] Test rate limiting

**Deliverables:**
- Comprehensive API test suite
- Complete API documentation
- Postman collection for testing

**Dependencies:**
- 8.1 Core API Endpoints

**Estimated Time:** 2-3 days

---

## Phase 9: Frontend Implementation (Week 13-14)

### 9.1 Frontend Foundation

**Tasks:**
- [ ] Set up Next.js with TypeScript
- [ ] Configure Tailwind CSS
- [ ] Install shadcn/ui components
- [ ] Create layout components (header, sidebar, footer)
- [ ] Implement authentication flow
- [ ] Create API client wrapper
- [ ] Set up routing

**Deliverables:**
- Working Next.js application
- Authentication working
- Basic layout implemented

**Dependencies:**
- 8.1 Core API Endpoints

**Estimated Time:** 4-5 days

---

### 9.2 Core UI Components

**Tasks:**
- [ ] Create name analysis form
- [ ] Create packaging upload form
- [ ] Create side-by-side comparison viewer
- [ ] Create similarity heatmap component
- [ ] Create risk gauge component
- [ ] Create product listing page
- [ ] Create product detail page

**Deliverables:**
- All core UI components implemented
- Responsive design
- User-friendly interface

**Dependencies:**
- 9.1 Frontend Foundation

**Estimated Time:** 5-6 days

---

### 9.3 Dashboard & Reports

**Tasks:**
- [ ] Create dashboard overview page
- [ ] Create analysis results page
- [ ] Create surveillance reports page
- [ ] Create report submission page
- [ ] Implement data visualization
- [ ] Add export functionality

**Deliverables:**
- Complete dashboard
- Reporting functionality
- Data visualization

**Dependencies:**
- 9.2 Core UI Components

**Estimated Time:** 3-4 days

---

## Phase 10: Integration & Testing (Week 15)

### 10.1 End-to-End Testing

**Tasks:**
- [ ] Create E2E test scenarios
- [ ] Test complete analysis workflows
- [ ] Test user authentication flows
- [ ] Test error handling
- [ ] Test performance under load
- [ ] Fix identified bugs

**Deliverables:**
- E2E test suite
- Bug fixes
- Performance optimization

**Dependencies:**
- 9.3 Dashboard & Reports

**Estimated Time:** 4-5 days

---

### 10.2 Security Audit

**Tasks:**
- [ ] Review authentication implementation
- [ ] Test authorization rules
- [ ] Check for SQL injection vulnerabilities
- [ ] Test file upload security
- [ ] Review API security
- [ ] Implement security recommendations

**Deliverables:**
- Security audit report
- Security fixes implemented
- Security documentation

**Dependencies:**
- 10.1 End-to-End Testing

**Estimated Time:** 2-3 days

---

## Phase 11: Deployment & Documentation (Week 16)

### 11.1 Production Deployment

**Tasks:**
- [ ] Set up Azure infrastructure
- [ ] Configure production database
- [ ] Set up object storage
- [ ] Deploy backend application
- [ ] Deploy frontend application
- [ ] Configure domain and SSL
- [ ] Set up monitoring and logging

**Deliverables:**
- Production environment live
- Monitoring configured
- Backup systems in place

**Dependencies:**
- 10.2 Security Audit

**Estimated Time:** 4-5 days

---

### 11.2 Documentation & Training

**Tasks:**
- [ ] Complete API documentation
- [ ] Write user guide
- [ ] Create admin guide
- [ ] Document deployment procedures
- [ ] Create troubleshooting guide
- [ ] Prepare training materials

**Deliverables:**
- Complete documentation
- Training materials
- Deployment runbook

**Dependencies:**
- 11.1 Production Deployment

**Estimated Time:** 2-3 days

---

## Post-MVP Enhancements

### Phase 12: Advanced Features (Future)

**Potential Enhancements:**
- [ ] Mobile app (Flutter)
- [ ] Real-time monitoring dashboard
- [ ] Advanced analytics and reporting
- [ ] Multi-language support (isiZulu)
- [ ] SAHPRA API integration
- [ ] Pharmacy system integration
- [ ] Automated alert notifications
- [ ] Geographic heatmaps
- [ ] Predictive analytics
- [ ] LLM-generated compliance summaries

---

## Resource Requirements

### Development Team

| Role | Allocation | Duration |
|------|-----------|----------|
| Backend Developer | Full-time | 16 weeks |
| Frontend Developer | Full-time | 8 weeks |
| ML Engineer | Full-time | 12 weeks |
| DevOps Engineer | Part-time | 16 weeks |
| QA Engineer | Part-time | 8 weeks |
| Technical Lead | Part-time | 16 weeks |

### Infrastructure

| Resource | Purpose | Cost Estimate |
|----------|---------|---------------|
| Azure App Service | Backend hosting | $200-400/month |
| Azure PostgreSQL | Database | $100-200/month |
| Azure Blob Storage | Image storage | $50-100/month |
| GPU VM | AI model inference | $300-500/month |
| Qdrant Cloud | Vector database | $100-200/month |
| Domain & SSL | Website | $50/year |

**Total Estimated Monthly Cost:** $750-1,400

---

## Risk Management

### Technical Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| OCR accuracy issues | High | Multiple OCR engines, manual review option |
| Model inference latency | Medium | GPU acceleration, model optimization |
| Vector search scalability | Medium | Start with FAISS, migrate to Qdrant |
| Data quality issues | High | Validation, preprocessing, manual review |

### Business Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| Regulatory changes | High | Modular design, regular compliance review |
| False positives | High | Calibrated thresholds, human-in-the-loop |
| Data privacy concerns | High | POPIA compliance, encryption, audit logs |
| User adoption | Medium | User training, intuitive UI, support |

---

## Success Metrics

### Technical KPIs

- API uptime: > 99%
- API response time: < 2 seconds (95th percentile)
- OCR accuracy: > 90%
- False positive rate: < 5%
- System can handle 100+ concurrent users

### Business KPIs

- Detect 80%+ of high-risk similarities
- Process 1000+ analyses per month
- User satisfaction score: > 4/5
- Zero security incidents
- SAHPRA validation achieved

---

## Dependencies & Prerequisites

### External Dependencies

- Azure account with South Africa region access
- GitHub account for CI/CD
- Domain name for production
- SSL certificate
- SAHPRA medicine database access (if available)

### Technical Prerequisites

- Python 3.12+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 15+
- Git

---

## Communication Plan

### Weekly Standups
- Review progress against plan
- Identify blockers
- Adjust timeline if needed

### Bi-weekly Demos
- Demonstrate completed features
- Gather stakeholder feedback
- Validate requirements

### Monthly Reviews
- Review overall progress
- Update risk register
- Plan next month's work

---

## Quality Assurance

### Code Quality Standards

- All code must pass linting (ruff, black, prettier)
- Type hints required for Python
- TypeScript strict mode enabled
- Minimum 80% test coverage
- All PRs require code review

### Testing Requirements

- Unit tests for all modules
- Integration tests for API endpoints
- E2E tests for critical workflows
- Performance testing before deployment
- Security testing before production

---

## Handover & Maintenance

### Post-Launch Support

- 2 weeks of intensive monitoring
- Bug fix priority queue
- User feedback collection
- Performance optimization
- Documentation updates

### Maintenance Plan

- Weekly security updates
- Monthly dependency updates
- Quarterly feature releases
- Annual security audit
- Continuous monitoring

---

**Document Version:** 1.0  
**Last Updated:** 2026-05-16  
**Status:** Planning Phase  
**Next Review:** Start of Phase 1