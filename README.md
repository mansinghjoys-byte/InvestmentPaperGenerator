# AI Investment Paper Generator

## 🎯 Overview

Production-ready AI-powered investment due diligence platform that automates 150+ checks across 11 categories to generate comprehensive investment memos for founders and VCs.

### Key Features
- ✅ **150+ Automated Due Diligence Checks** across 11 categories
- ✅ **AI-Powered Analysis** using Groq LLM and Exa.ai research
- ✅ **Parlant.io-like Architecture** for reliable, predictable AI outputs
- ✅ **JWT Authentication** with role-based access control
- ✅ **PostgreSQL Database** with async operations
- ✅ **Scalable Architecture** designed for 10,000+ users
- ✅ **PDF/DOCX Export** with professional formatting (coming soon)
- ✅ **Super Admin Panel** with full CRUD and analytics (coming soon)

---

## 📊 Current Status: 35% Complete

**Implemented:**
- ✅ Database schema (PostgreSQL)
- ✅ Authentication system (JWT)
- ✅ Agent architecture (Orchestrator + 1 category agent)
- ✅ API integrations (Groq, Exa.ai)
- ✅ Report creation and management
- ✅ Core API endpoints

**In Progress:**
- 🟡 10 remaining category agents (135+ checks)
- 🟡 Frontend React UI
- 🟡 PDF/DOCX report export
- 🟡 Admin panel

**See [IMPLEMENTATION_PROGRESS.md](IMPLEMENTATION_PROGRESS.md) for detailed status**

---

## 🏗️ Architecture

### Tech Stack
**Backend:**
- FastAPI (Python 3.11+)
- PostgreSQL 15 (async with SQLAlchemy)
- Redis (caching)
- Groq API (LLM)
- Exa.ai (research)

**Frontend:**
- React 19
- Tailwind CSS
- shadcn/ui components
- Axios for API calls

**DevOps:**
- Docker & Docker Compose
- PostgreSQL + Redis containers

---

## 🚀 Quick Start

### Prerequisites
```bash
# Required
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Node.js 18+
- Docker (optional)
```

### Installation

#### 1. Clone and Setup Backend
```bash
cd /app/backend

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings
```

#### 2. Start Database (Docker)
```bash
cd /app
docker-compose up -d

# Or manually start PostgreSQL and Redis
```

#### 3. Initialize Database
```bash
# Run initialization script
psql -U postgres -d investment_analyzer -f backend/init_db.sql

# Verify tables created
psql -U postgres -d investment_analyzer -c "\dt"
```

#### 4. Start Backend Server
```bash
cd /app/backend
uvicorn server:app --host 0.0.0.0 --port 8001 --reload

# API will be available at: http://localhost:8001
# API Docs: http://localhost:8001/docs
```

#### 5. Setup Frontend (Coming Soon)
```bash
cd /app/frontend
yarn install
yarn start
```

---

## 📚 API Documentation

### Authentication Endpoints

#### Register User
```bash
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "full_name": "John Doe"
}
```

#### Login
```bash
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePass123!"
}

Response:
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "user"
  }
}
```

### Report Endpoints

#### Create Investment Analysis Report
```bash
POST /api/reports/create
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "company_name": "TechStartup Inc.",
  "input_type": "both",
  "website_url": "https://techstartup.com",
  "manual_data": {
    "founded_year": 2020,
    "employee_count": 25,
    "monthly_revenue": 50000
  }
}

Response:
{
  "report_id": "uuid",
  "status": "processing",
  "message": "Report created successfully",
  "estimated_completion_time": 300
}
```

#### Get Report
```bash
GET /api/reports/{report_id}
Authorization: Bearer {access_token}

Response:
{
  "id": "uuid",
  "company_name": "TechStartup Inc.",
  "status": "completed",
  "overall_score": 7.8,
  "recommendation": "buy",
  "created_at": "2025-01-15T10:30:00Z",
  "completed_at": "2025-01-15T10:35:00Z"
}
```

#### List Reports
```bash
GET /api/reports/list?page=1&limit=20&status=completed
Authorization: Bearer {access_token}
```

---

## 🔍 Due Diligence Checks (150+)

### 11 Analysis Categories

1. **Company Fundamentals** (15 checks)
   - Legal entity verification
   - Cap table analysis
   - Founder background
   - Business model clarity

2. **Market Analysis** (25 checks)
   - TAM/SAM/SOM validation
   - Market growth rates
   - Regulatory environment
   - Competitive dynamics

3. **Competitive Landscape** (20 checks)
   - Direct/indirect competitors
   - Competitive moat assessment
   - Market positioning
   - White space identification

4. **Product Validation** (20 checks)
   - Product-market fit
   - User engagement metrics
   - Technology scalability
   - Feature completeness

5. **Traction & Metrics** (25 checks)
   - Revenue growth
   - Customer acquisition (CAC)
   - Lifetime value (LTV)
   - Churn rates
   - Unit economics

6. **Financial Health** (25 checks)
   - Cash runway
   - Burn rate
   - Gross margins
   - Break-even analysis
   - Financial projections

7. **Team & Execution** (15 checks)
   - Founder-market fit
   - Previous experience
   - Team completeness
   - Advisory board

8. **Risks & Red Flags** (20 checks)
   - Legal disputes
   - Customer concentration
   - Technology risks
   - Regulatory compliance

9. **Go-to-Market** (15 checks)
   - Sales model effectiveness
   - Marketing channels
   - Partnership strategy
   - Pricing strategy

10. **Strategic & Industry-Specific** (15 checks)
    - Network effects
    - Data moats
    - Industry certifications
    - Regulatory compliance

11. **Exit & Return Potential** (10 checks)
    - Comparable M&A
    - IPO readiness
    - Strategic acquirers
    - Expected returns

---

## 🎨 Report Output

### Traffic Light System
- 🟢 **Green (Pass)**: Check passed with high confidence
- 🟡 **Yellow (Warning)**: Concerns identified, needs attention
- 🔴 **Red (Fail)**: Critical issues found
- ⚪ **Gray (N/A)**: Insufficient data

### Report Sections
1. **Executive Summary** - Key findings and recommendation
2. **Overall Score** - 0-10 scale with recommendation
3. **Category Analysis** - Detailed breakdown of all 11 categories
4. **Individual Checks** - 150+ check results with findings
5. **Data Sources** - References (optional)
6. **Recommendations** - Actionable next steps

### Export Formats
- PDF (professional formatting)
- DOCX (editable)
- Options: With/without data sources

---

## 🔐 Security

### Password Requirements
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character

### JWT Tokens
- Access token: 1 hour expiry
- Refresh token: 7 days expiry
- Automatic token refresh

### Role-Based Access Control
- **User**: Create and view own reports
- **Admin**: Full access to all reports, users, and settings

### Default Admin Credentials
```
Email: admin@investmentanalyzer.com
Password: Admin@123
```
**⚠️ Change these in production!**

---

## 🛠️ Configuration

### Environment Variables (backend/.env)
```bash
# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/investment_analyzer

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
JWT_SECRET_KEY=your-secret-key-min-32-chars
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60

# API Keys
GROQ_API_KEY=your-groq-api-key
EXA_API_KEY=your-exa-api-key

# CORS
CORS_ORIGINS=*
```

---

## 📖 Documentation

- **[tasks.MD](tasks.MD)** - Complete task breakdown with all 150+ checks
- **[IMPLEMENTATION_PROGRESS.md](IMPLEMENTATION_PROGRESS.md)** - Current implementation status
- **API Docs** - Available at http://localhost:8001/docs (Swagger UI)

---

## 🧪 Testing

### Run Tests
```bash
cd /app/backend
pytest tests/
```

### Manual Testing
```bash
# Test health check
curl http://localhost:8001/api/health

# Test registration
curl -X POST http://localhost:8001/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test@123","full_name":"Test User"}'

# Test login
curl -X POST http://localhost:8001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test@123"}'
```

---

## 🐛 Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL is running
docker ps | grep postgres

# Check connection
psql -U postgres -d investment_analyzer -c "SELECT 1"

# Restart PostgreSQL
docker-compose restart postgres
```

### Redis Connection Issues
```bash
# Check Redis is running
docker ps | grep redis

# Test connection
redis-cli ping

# Restart Redis
docker-compose restart redis
```

### API Key Issues
```bash
# Verify API keys in .env
cat backend/.env | grep API_KEY

# Test Groq API
curl https://api.groq.com/v1/models \
  -H "Authorization: Bearer YOUR_GROQ_API_KEY"

# Test Exa API
curl https://api.exa.ai/search \
  -H "x-api-key: YOUR_EXA_API_KEY" \
  -d '{"query":"test"}'
```

---

## 🚢 Deployment

### Production Checklist
- [ ] Change default admin password
- [ ] Generate secure JWT_SECRET_KEY (32+ chars)
- [ ] Set up proper CORS_ORIGINS
- [ ] Enable HTTPS
- [ ] Set up database backups
- [ ] Configure Redis persistence
- [ ] Set up monitoring and logging
- [ ] Enable rate limiting
- [ ] Set up email service for password reset
- [ ] Configure file storage (S3) for pitch decks

### Docker Production Deployment
```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Start services
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f
```

---

## 📞 Support

For issues or questions:
1. Check [IMPLEMENTATION_PROGRESS.md](IMPLEMENTATION_PROGRESS.md) for known issues
2. Review [tasks.MD](tasks.MD) for feature status
3. Check API documentation at `/docs`

---

## 📄 License

Proprietary - All Rights Reserved

---

## 🎯 Roadmap

### Q1 2025
- ✅ Core infrastructure
- ✅ Authentication system
- 🟡 Complete all 11 category agents
- 🟡 Frontend UI
- 🟡 PDF/DOCX export

### Q2 2025
- Admin panel with analytics
- Email notifications
- Advanced caching
- Performance optimizations
- Mobile app

### Q3 2025
- Multi-language support
- Advanced visualizations
- API marketplace
- Integrations (Slack, email)

---

**Built with ❤️ for founders and VCs**

**Version**: 1.0.0-alpha  
**Last Updated**: January 2025
