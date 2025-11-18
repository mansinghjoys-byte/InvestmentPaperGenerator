# AI Investment Paper Generator - Production Implementation Tasks

## Project Overview
Production-ready AI-powered investment due diligence platform for founders and VCs. Performs 150+ automated checks across 11 categories, generates comprehensive investment memos with PDF/DOCX export.

---

## PHASE 1: INFRASTRUCTURE & DATABASE SETUP

### Task 1.1: Docker & PostgreSQL Setup
**Status:** ✅ Completed
**Priority:** Critical
**Dependencies:** None

**Requirements:**
- Create docker-compose.yml with PostgreSQL 15+
- Configure environment variables
- Set up database initialization scripts
- Configure connection pooling for 10,000+ users

**Files to Create:**
- `/app/docker-compose.yml`
- `/app/backend/.env` (update with PostgreSQL config)
- `/app/backend/init_db.sql`

**Technical Details:**
```yaml
PostgreSQL Configuration:
- Port: 5432
- Max connections: 500
- Shared buffers: 256MB
- Effective cache size: 1GB
```

---

### Task 1.2: Database Schema Design
**Status:** ✅ Completed
**Priority:** Critical
**Dependencies:** Task 1.1

**Database Tables:**

1. **users**
   - id (UUID, PK)
   - email (VARCHAR, UNIQUE, NOT NULL)
   - password_hash (VARCHAR, NOT NULL)
   - full_name (VARCHAR)
   - role (ENUM: 'user', 'admin')
   - created_at (TIMESTAMP)
   - updated_at (TIMESTAMP)
   - is_active (BOOLEAN)
   - last_login (TIMESTAMP)

2. **reports**
   - id (UUID, PK)
   - user_id (UUID, FK -> users.id)
   - company_name (VARCHAR, NOT NULL)
   - status (ENUM: 'pending', 'processing', 'completed', 'failed')
   - input_type (ENUM: 'pitch_deck', 'manual', 'both')
   - pitch_deck_url (TEXT)
   - website_url (TEXT)
   - manual_data (JSONB)
   - overall_score (DECIMAL)
   - recommendation (ENUM: 'strong_buy', 'buy', 'hold', 'pass', 'strong_pass')
   - created_at (TIMESTAMP)
   - updated_at (TIMESTAMP)
   - completed_at (TIMESTAMP)
   - processing_time_seconds (INTEGER)

3. **analysis_categories**
   - id (UUID, PK)
   - report_id (UUID, FK -> reports.id)
   - category_name (VARCHAR) -- e.g., 'Company Fundamentals'
   - category_score (DECIMAL)
   - total_checks (INTEGER)
   - passed_checks (INTEGER)
   - failed_checks (INTEGER)
   - warning_checks (INTEGER)
   - created_at (TIMESTAMP)

4. **analysis_checks**
   - id (UUID, PK)
   - category_id (UUID, FK -> analysis_categories.id)
   - check_name (VARCHAR)
   - check_description (TEXT)
   - status (ENUM: 'pass', 'warning', 'fail', 'not_applicable')
   - confidence_score (DECIMAL) -- AI confidence level
   - findings (TEXT)
   - data_sources (JSONB) -- Array of sources with URLs
   - recommendations (TEXT)
   - created_at (TIMESTAMP)

5. **agent_logs**
   - id (UUID, PK)
   - report_id (UUID, FK -> reports.id)
   - agent_name (VARCHAR)
   - task_description (TEXT)
   - status (ENUM: 'started', 'completed', 'failed')
   - input_data (JSONB)
   - output_data (JSONB)
   - error_message (TEXT)
   - execution_time_ms (INTEGER)
   - created_at (TIMESTAMP)

6. **admin_settings**
   - id (UUID, PK)
   - setting_key (VARCHAR, UNIQUE)
   - setting_value (JSONB)
   - description (TEXT)
   - updated_by (UUID, FK -> users.id)
   - updated_at (TIMESTAMP)

7. **check_weights**
   - id (UUID, PK)
   - category_name (VARCHAR)
   - check_name (VARCHAR)
   - weight (DECIMAL) -- Importance multiplier
   - is_critical (BOOLEAN) -- If fail, entire category fails
   - updated_by (UUID, FK -> users.id)
   - updated_at (TIMESTAMP)

8. **api_usage**
   - id (UUID, PK)
   - report_id (UUID, FK -> reports.id)
   - api_provider (VARCHAR) -- 'groq', 'exa'
   - api_endpoint (VARCHAR)
   - tokens_used (INTEGER)
   - cost_usd (DECIMAL)
   - created_at (TIMESTAMP)

**Files to Create:**
- `/app/backend/database/schema.py` (SQLAlchemy models)
- `/app/backend/database/connection.py` (DB connection handler)

---

## PHASE 2: AUTHENTICATION & SECURITY

### Task 2.1: JWT Authentication System
**Status:** ✅ Completed
**Priority:** Critical
**Dependencies:** Task 1.2

**Endpoints:**

1. **POST /api/auth/register**
   - Payload:
     ```json
     {
       "email": "user@example.com",
       "password": "SecurePass123!",
       "full_name": "John Doe"
     }
     ```
   - Response:
     ```json
     {
       "message": "User registered successfully",
       "user_id": "uuid"
     }
     ```

2. **POST /api/auth/login**
   - Payload:
     ```json
     {
       "email": "user@example.com",
       "password": "SecurePass123!"
     }
     ```
   - Response:
     ```json
     {
       "access_token": "jwt_token",
       "refresh_token": "refresh_token",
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

3. **POST /api/auth/refresh**
   - Payload:
     ```json
     {
       "refresh_token": "refresh_token"
     }
     ```

4. **POST /api/auth/logout**
   - Headers: Authorization: Bearer {token}

5. **POST /api/auth/forgot-password**
   - Payload:
     ```json
     {
       "email": "user@example.com"
     }
     ```

6. **POST /api/auth/reset-password**
   - Payload:
     ```json
     {
       "token": "reset_token",
       "new_password": "NewSecurePass123!"
     }
     ```

**Security Features:**
- Password hashing with bcrypt (12 rounds)
- JWT tokens with 1-hour expiry
- Refresh tokens with 7-day expiry
- Rate limiting (5 login attempts per 15 minutes)
- Password complexity requirements
- Email verification (optional)

**Files to Create:**
- `/app/backend/auth/jwt_handler.py`
- `/app/backend/auth/password_utils.py`
- `/app/backend/auth/middleware.py`
- `/app/backend/routers/auth.py`

---

### Task 2.2: Role-Based Access Control (RBAC)
**Status:** ⏳ Pending
**Priority:** High
**Dependencies:** Task 2.1

**Roles:**
- **user**: Can create/view own reports
- **admin**: Full access to all reports, users, settings

**Middleware:**
- `@require_auth` - Verify JWT token
- `@require_role("admin")` - Admin-only endpoints
- `@require_ownership` - Users can only access their own data

**Files to Create:**
- `/app/backend/auth/rbac.py`
- `/app/backend/auth/decorators.py`

---

## PHASE 3: AI AGENT ARCHITECTURE (PARLANT.IO-LIKE)

### Task 3.1: Orchestrator Agent Core
**Status:** ⏳ Pending
**Priority:** Critical
**Dependencies:** Task 2.2

**Orchestrator Responsibilities:**
1. Receives user request (pitch deck + website + manual data)
2. Plans execution strategy (parallel vs sequential)
3. Delegates tasks to specialized sub-agents
4. Aggregates results from all agents
5. Calculates overall score and recommendation
6. Generates final report

**Architecture Pattern:**
```python
class OrchestratorAgent:
    def __init__(self):
        self.sub_agents = {
            'company_fundamentals': CompanyFundamentalsAgent(),
            'market_analysis': MarketAnalysisAgent(),
            'competitive_landscape': CompetitiveLandscapeAgent(),
            'product_validation': ProductValidationAgent(),
            'traction_metrics': TractionMetricsAgent(),
            'financial_health': FinancialHealthAgent(),
            'team_execution': TeamExecutionAgent(),
            'risks_red_flags': RisksRedFlagsAgent(),
            'go_to_market': GoToMarketAgent(),
            'strategic_industry': StrategicIndustryAgent(),
            'exit_potential': ExitPotentialAgent()
        }
        self.utility_agents = {
            'web_scraper': WebScraperAgent(),
            'data_extractor': DataExtractorAgent(),
            'financial_calculator': FinancialCalculatorAgent(),
            'research_agent': ResearchAgent()
        }
    
    async def process_investment_analysis(self, report_id: str):
        # Implementation
        pass
```

**Anti-Hallucination Measures:**
1. **Source Attribution**: Every finding must include source URL
2. **Confidence Scoring**: AI assigns confidence (0-1) to each check
3. **Fact Verification**: Cross-reference multiple sources
4. **Structured Output**: Use JSON schemas to constrain responses
5. **Validation Layer**: Verify numerical data consistency
6. **Fallback Mechanisms**: Use "Data Not Available" instead of guessing

**Files to Create:**
- `/app/backend/agents/orchestrator.py`
- `/app/backend/agents/base_agent.py`
- `/app/backend/agents/config.py`

---

### Task 3.2: Web Scraper & Data Extraction Agents
**Status:** ⏳ Pending
**Priority:** High
**Dependencies:** Task 3.1

**Web Scraper Agent:**
- Scrapes company website
- Extracts: team info, product description, pricing, contact
- Handles JavaScript-rendered sites
- Respects robots.txt

**Data Extractor Agent:**
- Parses pitch deck PDFs
- Extracts: financials, market size, team, traction metrics
- OCR for images in PDFs

**Research Agent (Exa.ai Integration):**
- Searches for company news, press releases
- Finds competitor information
- Gathers market research reports
- Validates company claims

**API Integrations:**
- Groq API: LLM for text analysis
- Exa.ai: Web search and research

**Files to Create:**
- `/app/backend/agents/web_scraper_agent.py`
- `/app/backend/agents/data_extractor_agent.py`
- `/app/backend/agents/research_agent.py`
- `/app/backend/integrations/groq_client.py`
- `/app/backend/integrations/exa_client.py`

---

### Task 3.3: Category-Specific Analysis Agents (11 Agents)
**Status:** ⏳ Pending
**Priority:** Critical
**Dependencies:** Task 3.2

**Agent 1: Company Fundamentals Agent (15 checks)**
1. Legal entity structure verification
2. Company registration validation
3. Cap table analysis
4. Funding history verification
5. Employee count validation
6. Office locations verification
7. Business model clarity
8. Mission statement alignment
9. IP/trademark status
10. Corporate governance
11. Founder background verification
12. Key personnel retention
13. Pivot history
14. Subsidiary relationships
15. Valuation trend analysis

**Agent 2: Market Analysis Agent (25 checks)**
1. TAM calculation validation
2. SAM realistic assessment
3. SOM achievability
4. Market growth rate verification
5. Geographic distribution
6. Market maturity stage
7. Regulatory environment impact
8. Market seasonality
9. Historical data consistency
10. Market concentration
11. Barrier to entry assessment
12. Market trends alignment
13. Demographic shifts
14. Technology adoption curves
15. Market saturation levels
16. Adjacent market opportunities
17. International expansion potential
18. B2B vs B2C dynamics
19. Enterprise vs SMB targeting
20. Vertical-specific nuances
21. Market timing assessment
22. Economic shock impact
23. Remote work trends
24. Cross-border accessibility
25. Market education level required

**Agent 3: Competitive Landscape Agent (20 checks)**
1. Direct competitor identification
2. Indirect competitor analysis
3. Competitor funding levels
4. Market share estimation
5. Competitive moat assessment
6. Product feature comparison
7. Pricing strategy comparison
8. Competitor growth rates
9. Recent M&A activity
10. Customer reviews analysis
11. Competitor team quality
12. Technology stack comparison
13. Patent landscape
14. GTM strategy comparison
15. Distribution channel comparison
16. Competitor churn rates
17. Competitive response time
18. White space identification
19. Competitive advantages validation
20. Future competitors assessment

**Agent 4: Product Validation Agent (20 checks)**
1. Product-market fit evidence
2. User engagement metrics
3. Product complexity analysis
4. Feature completeness
5. Product differentiation
6. Technology scalability
7. Product quality indicators
8. UI/UX quality evaluation
9. Development velocity
10. Technical debt indicators
11. API documentation quality
12. Mobile vs web maturity
13. Integration capabilities
14. Customization flexibility
15. Security certifications
16. Accessibility features
17. Product versioning
18. Beta vs production gaps
19. Pricing tiers rationality
20. Freemium conversion rates

**Agent 5: Traction & Metrics Agent (25 checks)**
1. Revenue growth consistency
2. Customer acquisition trends
3. MRR/ARR validation
4. CAC calculation accuracy
5. LTV estimation
6. LTV:CAC ratio health
7. Churn rate validation
8. Net Revenue Retention
9. Gross margin sustainability
10. Unit economics profitability
11. Payback period
12. Active vs registered users
13. DAU/MAU engagement
14. Cohort retention analysis
15. Revenue concentration
16. Sales pipeline quality
17. Average contract value
18. Sales cycle length
19. Lead generation effectiveness
20. Organic vs paid growth
21. Viral coefficient
22. Net Promoter Score
23. Customer testimonials
24. Logo validation
25. Expansion revenue

**Agent 6: Financial Health Agent (25 checks)**
1. Cash runway calculation
2. Burn rate trend
3. Gross profit margin
4. Operating expense breakdown
5. R&D spending appropriateness
6. Sales & marketing efficiency
7. G&A expense reasonableness
8. Working capital requirements
9. Accounts receivable aging
10. Debt obligations
11. Revenue recognition policy
12. GAAP vs non-GAAP reconciliation
13. Audited vs unaudited financials
14. Historical projections variance
15. Revenue diversity
16. Deferred revenue analysis
17. Capital efficiency metrics
18. Break-even timeline
19. Scenario analysis modeling
20. Hidden liabilities
21. Related party transactions
22. Stock-based compensation
23. Foreign exchange exposure
24. Tax liability
25. Fundraising dilution impact

**Agent 7: Team & Execution Agent (15 checks)**
1. Founder-market fit
2. Previous startup experience
3. Technical co-founder presence
4. Domain expertise validation
5. Team completeness
6. Advisory board quality
7. Glassdoor ratings
8. Key person dependency risk
9. Founder commitment
10. Team scalability
11. Organizational structure
12. Remote vs in-person dynamics
13. Diversity metrics
14. Previous exits/failures
15. Founder references

**Agent 8: Risks & Red Flags Agent (20 checks)**
1. Regulatory compliance gaps
2. Legal disputes/litigation
3. Customer concentration risk
4. Technology obsolescence
5. Supplier dependency
6. Data breach history
7. Founder disputes
8. Previous down rounds
9. Unrealistic projections
10. Missing key team members
11. High employee turnover
12. Negative press sentiment
13. Pitch deck inconsistencies
14. Patent gaps (patent-heavy industries)
15. Single distribution channel dependency
16. Macro economic sensitivity
17. Platform risk
18. Founder vesting gaps
19. Missing insurance coverage
20. ESG concerns

**Agent 9: Go-to-Market Agent (15 checks)**
1. Sales model appropriateness
2. Marketing channel effectiveness
3. Partnership strategy quality
4. Distribution scalability
5. Brand awareness metrics
6. Content marketing & SEO
7. Social media engagement
8. Community building
9. Customer success maturity
10. Sales team productivity
11. Geographic expansion strategy
12. Pricing competitive positioning
13. Free-to-paid conversion
14. Referral program effectiveness
15. Event strategy ROI

**Agent 10: Strategic & Industry-Specific Agent (15 checks)**
1. Industry-specific KPIs
2. Network effects strength
3. Data moat development
4. API-first strategy
5. Open source risks/benefits
6. Vertical SaaS metrics
7. Marketplace liquidity
8. Hardware-software integration
9. Subscription vs transactional mix
10. International regulatory compliance
11. Industry certifications
12. Sustainability considerations
13. AI/ML model performance
14. Blockchain tokenomics (if applicable)
15. Clinical trials/FDA (healthcare/biotech)

**Agent 11: Exit & Return Potential Agent (10 checks)**
1. Comparable M&A transactions
2. IPO readiness assessment
3. Strategic acquirer identification
4. Exit multiple expectations
5. Path to $100M+ revenue
6. Founder exit intentions
7. Ownership dilution impact
8. Liquidation preference stack
9. Expected fund return
10. Time to exit estimation

**Files to Create:**
- `/app/backend/agents/company_fundamentals_agent.py`
- `/app/backend/agents/market_analysis_agent.py`
- `/app/backend/agents/competitive_landscape_agent.py`
- `/app/backend/agents/product_validation_agent.py`
- `/app/backend/agents/traction_metrics_agent.py`
- `/app/backend/agents/financial_health_agent.py`
- `/app/backend/agents/team_execution_agent.py`
- `/app/backend/agents/risks_red_flags_agent.py`
- `/app/backend/agents/go_to_market_agent.py`
- `/app/backend/agents/strategic_industry_agent.py`
- `/app/backend/agents/exit_potential_agent.py`

---

### Task 3.4: Financial Calculator Agent
**Status:** ⏳ Pending
**Priority:** High
**Dependencies:** Task 3.3

**Calculations:**
1. TAM/SAM/SOM calculations
2. LTV:CAC ratio
3. Cash runway
4. Burn rate
5. Unit economics
6. Break-even analysis
7. DCF modeling
8. Comparable company analysis
9. Exit multiple projections

**Files to Create:**
- `/app/backend/agents/financial_calculator_agent.py`
- `/app/backend/utils/financial_formulas.py`

---

## PHASE 4: API ENDPOINTS

### Task 4.1: Report Management APIs
**Status:** ⏳ Pending
**Priority:** Critical
**Dependencies:** Task 3.4

**Endpoints:**

1. **POST /api/reports/create**
   - Auth: Required (User/Admin)
   - Payload:
     ```json
     {
       "company_name": "TechStartup Inc.",
       "input_type": "both",
       "pitch_deck_file": "base64_encoded_pdf",
       "website_url": "https://techstartup.com",
       "manual_data": {
         "founded_year": 2020,
         "employee_count": 25,
         "monthly_revenue": 50000,
         "funding_raised": 2000000
       }
     }
     ```
   - Response:
     ```json
     {
       "report_id": "uuid",
       "status": "processing",
       "estimated_completion_time": 300
     }
     ```

2. **GET /api/reports/{report_id}**
   - Auth: Required (User can only access own reports, Admin can access all)
   - Response:
     ```json
     {
       "id": "uuid",
       "company_name": "TechStartup Inc.",
       "status": "completed",
       "overall_score": 7.8,
       "recommendation": "buy",
       "created_at": "2025-01-15T10:30:00Z",
       "completed_at": "2025-01-15T10:35:00Z",
       "processing_time_seconds": 285,
       "categories": [
         {
           "name": "Company Fundamentals",
           "score": 8.2,
           "total_checks": 15,
           "passed": 12,
           "warnings": 2,
           "failed": 1
         }
       ]
     }
     ```

3. **GET /api/reports/{report_id}/details**
   - Auth: Required
   - Query Params: `include_references=true/false`
   - Response: Full detailed report with all 150+ checks

4. **GET /api/reports/{report_id}/export**
   - Auth: Required
   - Query Params: `format=pdf/docx`, `include_references=true/false`
   - Response: File download

5. **GET /api/reports/list**
   - Auth: Required
   - Query Params: `page=1`, `limit=20`, `status=all/completed/processing/failed`
   - Response: Paginated list of user's reports

6. **DELETE /api/reports/{report_id}**
   - Auth: Required (Owner or Admin)
   - Response: Success message

**Files to Create:**
- `/app/backend/routers/reports.py`
- `/app/backend/services/report_service.py`

---

### Task 4.2: User Management APIs
**Status:** ⏳ Pending
**Priority:** Medium
**Dependencies:** Task 2.1

**Endpoints:**

1. **GET /api/users/me**
   - Auth: Required
   - Response: Current user profile

2. **PUT /api/users/me**
   - Auth: Required
   - Payload: Update profile (email, full_name)

3. **PUT /api/users/me/password**
   - Auth: Required
   - Payload: Change password

4. **GET /api/users/me/reports-summary**
   - Auth: Required
   - Response: Statistics (total reports, avg score, etc.)

**Files to Create:**
- `/app/backend/routers/users.py`
- `/app/backend/services/user_service.py`

---

### Task 4.3: Admin APIs
**Status:** ⏳ Pending
**Priority:** Medium
**Dependencies:** Task 2.2, Task 4.1, Task 4.2

**Endpoints:**

1. **GET /api/admin/users**
   - Auth: Admin only
   - Query Params: `page=1`, `limit=50`, `search=email`
   - Response: Paginated list of all users

2. **GET /api/admin/users/{user_id}**
   - Auth: Admin only
   - Response: User details with reports

3. **PUT /api/admin/users/{user_id}**
   - Auth: Admin only
   - Payload: Update user (role, is_active)

4. **DELETE /api/admin/users/{user_id}**
   - Auth: Admin only
   - Response: Soft delete user

5. **GET /api/admin/reports**
   - Auth: Admin only
   - Query Params: `page=1`, `limit=50`, `user_id=uuid`, `status=all`
   - Response: All reports across all users

6. **GET /api/admin/settings**
   - Auth: Admin only
   - Response: All admin settings

7. **PUT /api/admin/settings/{setting_key}**
   - Auth: Admin only
   - Payload:
     ```json
     {
       "setting_value": {
         "max_reports_per_user": 10,
         "report_retention_days": 90
       }
     }
     ```

8. **GET /api/admin/check-weights**
   - Auth: Admin only
   - Response: All check weights and critical flags

9. **PUT /api/admin/check-weights/{check_id}**
   - Auth: Admin only
   - Payload:
     ```json
     {
       "weight": 1.5,
       "is_critical": true
     }
     ```

10. **GET /api/admin/analytics**
    - Auth: Admin only
    - Response: Platform analytics (total users, reports, API usage, costs)

11. **GET /api/admin/api-usage**
    - Auth: Admin only
    - Query Params: `start_date=2025-01-01`, `end_date=2025-01-31`
    - Response: API usage and costs breakdown

**Files to Create:**
- `/app/backend/routers/admin.py`
- `/app/backend/services/admin_service.py`

---

### Task 4.4: Health & Status APIs
**Status:** ⏳ Pending
**Priority:** Low
**Dependencies:** None

**Endpoints:**

1. **GET /api/health**
   - Response: Service health status

2. **GET /api/status**
   - Response: System status (DB connection, API availability)

**Files to Create:**
- `/app/backend/routers/health.py`

---

## PHASE 5: REPORT GENERATION & EXPORT

### Task 5.1: Report Template Design
**Status:** ⏳ Pending
**Priority:** High
**Dependencies:** Task 3.3

**Report Structure:**

1. **Executive Summary** (1 page)
   - Company overview
   - Overall recommendation
   - Key findings (top 5 strengths, top 5 concerns)
   - Investment score with traffic lights

2. **Category Analysis** (11 sections)
   - Category name and score
   - Traffic light status (🟢🟡🔴)
   - Individual check results
   - Detailed findings
   - Recommendations
   - Data sources (optional)

3. **Financial Projections** (1-2 pages)
   - Revenue projections
   - Break-even analysis
   - Expected returns

4. **Risk Assessment** (1 page)
   - Critical risks
   - Mitigation strategies

5. **Appendix**
   - Methodology
   - Data sources
   - Disclaimers

**Files to Create:**
- `/app/backend/report_generation/template_base.py`
- `/app/backend/report_generation/scoring_engine.py`

---

### Task 5.2: PDF Export
**Status:** ⏳ Pending
**Priority:** High
**Dependencies:** Task 5.1

**Libraries:**
- reportlab or weasyprint for PDF generation

**Features:**
- Professional formatting
- Charts and graphs
- Page numbers and headers
- Table of contents

**Files to Create:**
- `/app/backend/report_generation/pdf_generator.py`

---

### Task 5.3: DOCX Export
**Status:** ⏳ Pending
**Priority:** High
**Dependencies:** Task 5.1

**Libraries:**
- python-docx for DOCX generation

**Features:**
- Editable format
- Consistent styling
- Charts and tables

**Files to Create:**
- `/app/backend/report_generation/docx_generator.py`

---

## PHASE 6: FRONTEND DEVELOPMENT

### Task 6.1: Authentication UI
**Status:** ⏳ Pending
**Priority:** Critical
**Dependencies:** Task 2.1

**Pages:**
1. Login page (`/login`)
2. Register page (`/register`)
3. Forgot password page (`/forgot-password`)
4. Reset password page (`/reset-password`)

**Features:**
- Form validation
- Error handling
- Loading states
- JWT token storage (httpOnly cookies or localStorage)

**Files to Create:**
- `/app/frontend/src/pages/Login.js`
- `/app/frontend/src/pages/Register.js`
- `/app/frontend/src/pages/ForgotPassword.js`
- `/app/frontend/src/pages/ResetPassword.js`
- `/app/frontend/src/context/AuthContext.js`
- `/app/frontend/src/utils/api.js`

---

### Task 6.2: User Dashboard
**Status:** ⏳ Pending
**Priority:** Critical
**Dependencies:** Task 6.1

**Dashboard Features:**
1. Reports list (table/grid view)
2. Create new report button
3. Statistics cards (total reports, avg score)
4. Search and filter
5. Pagination

**Components:**
- Reports table with status badges
- Score visualization (progress bars, color coding)
- Quick actions (view, download, delete)

**Files to Create:**
- `/app/frontend/src/pages/Dashboard.js`
- `/app/frontend/src/components/ReportsList.js`
- `/app/frontend/src/components/StatsCards.js`

---

### Task 6.3: Report Creation Interface
**Status:** ⏳ Pending
**Priority:** Critical
**Dependencies:** Task 6.2

**Two Input Methods:**

1. **Upload Pitch Deck + Website URL**
   - File upload (drag & drop)
   - Website URL input
   - Validation

2. **Manual Form Entry**
   - Multi-step form
   - Sections: Company Info, Financials, Team, Traction
   - Auto-save drafts

**Features:**
- Progress indicator
- Real-time validation
- Preview before submission
- Option to combine both methods

**Files to Create:**
- `/app/frontend/src/pages/CreateReport.js`
- `/app/frontend/src/components/FileUpload.js`
- `/app/frontend/src/components/ManualEntryForm.js`

---

### Task 6.4: Report Viewing Interface
**Status:** ⏳ Pending
**Priority:** Critical
**Dependencies:** Task 6.3

**Report View Features:**
1. Executive summary card
2. Overall score with gauge chart
3. Category breakdown (accordion/tabs)
4. Individual check results with traffic lights
5. Toggle references on/off
6. Export buttons (PDF/DOCX with/without references)
7. Share report (optional)

**Visualizations:**
- Radar chart for category scores
- Bar charts for check distributions
- Trend charts for financial metrics

**Files to Create:**
- `/app/frontend/src/pages/ReportView.js`
- `/app/frontend/src/components/ExecutiveSummary.js`
- `/app/frontend/src/components/CategoryAccordion.js`
- `/app/frontend/src/components/CheckResult.js`
- `/app/frontend/src/components/ScoreGauge.js`

---

### Task 6.5: Admin Panel
**Status:** ⏳ Pending
**Priority:** Medium
**Dependencies:** Task 4.3

**Admin Panel Sections:**

1. **Dashboard**
   - Platform statistics
   - Recent activity
   - API usage charts

2. **Users Management**
   - Users list with search
   - Edit user (role, status)
   - View user reports

3. **Reports Management**
   - All reports across users
   - Filter by user, status, date
   - Bulk actions

4. **Settings**
   - Check weights configuration
   - Business logic settings
   - System configurations

5. **Analytics**
   - API usage and costs
   - Report generation trends
   - User engagement metrics

**Files to Create:**
- `/app/frontend/src/pages/admin/AdminDashboard.js`
- `/app/frontend/src/pages/admin/UsersManagement.js`
- `/app/frontend/src/pages/admin/ReportsManagement.js`
- `/app/frontend/src/pages/admin/Settings.js`
- `/app/frontend/src/pages/admin/Analytics.js`
- `/app/frontend/src/components/admin/UserTable.js`
- `/app/frontend/src/components/admin/CheckWeightsEditor.js`

---

### Task 6.6: Responsive Design & UX Polish
**Status:** ⏳ Pending
**Priority:** Medium
**Dependencies:** Task 6.5

**Features:**
- Mobile-responsive design
- Loading skeletons
- Empty states
- Error boundaries
- Toast notifications
- Dark mode support (optional)

**Files to Update:**
- All component files
- `/app/frontend/src/index.css`

---

## PHASE 7: OPTIMIZATION & PRODUCTION READINESS

### Task 7.1: Performance Optimization
**Status:** ⏳ Pending
**Priority:** High
**Dependencies:** All previous tasks

**Backend Optimizations:**
1. Database indexing on frequently queried fields
2. Query optimization (N+1 problem)
3. Connection pooling configuration
4. Caching layer (Redis for report results)
5. Async processing for long-running tasks (Celery)
6. Rate limiting on API endpoints

**Frontend Optimizations:**
1. Code splitting
2. Lazy loading
3. Image optimization
4. Bundle size reduction
5. React.memo and useMemo
6. Virtual scrolling for large lists

**Files to Create:**
- `/app/backend/cache/redis_client.py`
- `/app/backend/tasks/celery_config.py`
- `/app/backend/middleware/rate_limiter.py`

---

### Task 7.2: Error Handling & Logging
**Status:** ⏳ Pending
**Priority:** High
**Dependencies:** Task 7.1

**Backend:**
- Structured logging (JSON format)
- Error tracking (Sentry integration optional)
- Request/response logging
- Agent execution logs

**Frontend:**
- Global error boundary
- API error handling
- User-friendly error messages
- Console error logging

**Files to Create:**
- `/app/backend/utils/logger.py`
- `/app/backend/middleware/error_handler.py`
- `/app/frontend/src/components/ErrorBoundary.js`

---

### Task 7.3: Testing
**Status:** ⏳ Pending
**Priority:** Medium
**Dependencies:** Task 7.2

**Backend Tests:**
- Unit tests for agents
- API endpoint tests
- Database tests
- Integration tests

**Frontend Tests:**
- Component tests
- Integration tests
- E2E tests (optional)

**Files to Create:**
- `/app/backend/tests/test_auth.py`
- `/app/backend/tests/test_agents.py`
- `/app/backend/tests/test_reports.py`
- `/app/frontend/src/tests/Login.test.js`

---

### Task 7.4: Security Hardening
**Status:** ⏳ Pending
**Priority:** Critical
**Dependencies:** Task 7.3

**Security Measures:**
1. SQL injection prevention (parameterized queries)
2. XSS prevention
3. CSRF protection
4. CORS configuration
5. Input validation and sanitization
6. File upload security
7. API key encryption
8. HTTPS enforcement
9. Security headers
10. Dependency vulnerability scanning

**Files to Update:**
- `/app/backend/server.py` (security middleware)
- `/app/backend/auth/middleware.py`

---

### Task 7.5: Documentation
**Status:** ⏳ Pending
**Priority:** Low
**Dependencies:** Task 7.4

**Documentation:**
1. API documentation (OpenAPI/Swagger)
2. Architecture diagrams
3. Deployment guide
4. User guide
5. Admin guide
6. Code documentation

**Files to Create:**
- `/app/docs/API.md`
- `/app/docs/ARCHITECTURE.md`
- `/app/docs/DEPLOYMENT.md`
- `/app/docs/USER_GUIDE.md`

---

## PHASE 8: DEPLOYMENT PREPARATION

### Task 8.1: Docker Production Setup
**Status:** ⏳ Pending
**Priority:** High
**Dependencies:** Task 7.5

**Containers:**
1. PostgreSQL
2. Backend (FastAPI)
3. Frontend (Nginx)
4. Redis (caching)
5. Celery (background tasks)

**Files to Create:**
- `/app/Dockerfile.backend`
- `/app/Dockerfile.frontend`
- `/app/docker-compose.prod.yml`
- `/app/nginx.conf`

---

### Task 8.2: Environment Configuration
**Status:** ⏳ Pending
**Priority:** High
**Dependencies:** Task 8.1

**Environment Variables:**
- Database credentials
- JWT secrets
- API keys (Groq, Exa.ai)
- CORS origins
- Email service (if password reset)
- Storage (S3 for reports)

**Files to Create:**
- `/app/.env.example`
- `/app/.env.production.example`

---

## DEPENDENCY GRAPH

```
Phase 1: Infrastructure
├── Task 1.1 (Docker/PostgreSQL)
└── Task 1.2 (Database Schema)

Phase 2: Authentication
├── Task 2.1 (JWT Auth) → depends on 1.2
└── Task 2.2 (RBAC) → depends on 2.1

Phase 3: AI Agents
├── Task 3.1 (Orchestrator) → depends on 2.2
├── Task 3.2 (Utility Agents) → depends on 3.1
├── Task 3.3 (Category Agents) → depends on 3.2
└── Task 3.4 (Financial Calculator) → depends on 3.3

Phase 4: APIs
├── Task 4.1 (Report APIs) → depends on 3.4
├── Task 4.2 (User APIs) → depends on 2.1
├── Task 4.3 (Admin APIs) → depends on 2.2, 4.1, 4.2
└── Task 4.4 (Health APIs) → independent

Phase 5: Report Generation
├── Task 5.1 (Templates) → depends on 3.3
├── Task 5.2 (PDF Export) → depends on 5.1
└── Task 5.3 (DOCX Export) → depends on 5.1

Phase 6: Frontend
├── Task 6.1 (Auth UI) → depends on 2.1
├── Task 6.2 (Dashboard) → depends on 6.1
├── Task 6.3 (Create Report) → depends on 6.2
├── Task 6.4 (View Report) → depends on 6.3
├── Task 6.5 (Admin Panel) → depends on 4.3
└── Task 6.6 (UX Polish) → depends on 6.5

Phase 7: Optimization
├── Task 7.1 (Performance) → depends on all Phase 6
├── Task 7.2 (Error Handling) → depends on 7.1
├── Task 7.3 (Testing) → depends on 7.2
├── Task 7.4 (Security) → depends on 7.3
└── Task 7.5 (Documentation) → depends on 7.4

Phase 8: Deployment
├── Task 8.1 (Docker Setup) → depends on 7.5
└── Task 8.2 (Environment) → depends on 8.1
```

---

## USER FLOWS

### Flow 1: New User Registration
1. User visits app → Landing page
2. Clicks "Sign Up"
3. Fills registration form (email, password, name)
4. System validates input
5. Creates user account
6. Sends welcome email (optional)
7. Redirects to dashboard

### Flow 2: Generate Investment Report (Pitch Deck + Website)
1. User logs in → Dashboard
2. Clicks "Create New Report"
3. Selects "Upload Pitch Deck + Website"
4. Uploads PDF file (drag & drop)
5. Enters company website URL
6. Clicks "Generate Report"
7. System shows processing status
8. Orchestrator agent delegates tasks to sub-agents
9. Each agent performs checks and returns results
10. System aggregates results and calculates score
11. Generates PDF/DOCX report
12. User receives notification (report ready)
13. User views report in dashboard
14. User downloads report (PDF/DOCX with/without references)

### Flow 3: Generate Investment Report (Manual Entry)
1. User logs in → Dashboard
2. Clicks "Create New Report"
3. Selects "Manual Entry"
4. Fills multi-step form:
   - Step 1: Company basics
   - Step 2: Financial data
   - Step 3: Team information
   - Step 4: Traction metrics
5. System auto-saves progress
6. Clicks "Submit" after completing all steps
7. Follows same processing flow as Flow 2

### Flow 4: Admin - Manage Check Weights
1. Admin logs in → Admin Dashboard
2. Navigates to "Settings" → "Check Weights"
3. Views list of all 150+ checks
4. Filters by category
5. Edits weight value (0.5 to 2.0)
6. Toggles "Critical" flag
7. Clicks "Save"
8. System updates scoring algorithm
9. New reports use updated weights

### Flow 5: Admin - View All Reports
1. Admin logs in → Admin Dashboard
2. Navigates to "Reports Management"
3. Views table of all reports across all users
4. Filters by user, status, date range
5. Searches by company name
6. Clicks on report → Views full details
7. Can export or delete report

---

## TECHNICAL STACK SUMMARY

**Backend:**
- FastAPI (Python 3.11+)
- PostgreSQL 15+ (in Docker)
- SQLAlchemy (ORM)
- Alembic (migrations)
- JWT (authentication)
- bcrypt (password hashing)
- Redis (caching)
- Celery (background tasks)
- Groq API (LLM)
- Exa.ai API (research)
- python-docx (DOCX export)
- reportlab/weasyprint (PDF export)

**Frontend:**
- React 19
- React Router
- Axios
- Tailwind CSS
- shadcn/ui components
- Chart.js or Recharts (visualizations)
- React Hook Form (forms)
- Zod (validation)

**DevOps:**
- Docker & Docker Compose
- Nginx (reverse proxy)
- PostgreSQL (Docker container)
- Redis (Docker container)

---

## CODING STANDARDS (SOLID PRINCIPLES)

### Single Responsibility Principle (SRP)
- Each agent handles one specific category
- Separate services for auth, reports, users, admin
- Utility functions in dedicated modules

### Open/Closed Principle (OCP)
- Base agent class for extension
- Plugin architecture for new checks
- Configurable scoring algorithms

### Liskov Substitution Principle (LSP)
- All agents implement BaseAgent interface
- Consistent method signatures

### Interface Segregation Principle (ISP)
- Separate interfaces for different agent types
- Minimal required methods

### Dependency Inversion Principle (DIP)
- Depend on abstractions (BaseAgent, DatabaseClient)
- Inject dependencies via constructors

---

## STATUS LEGEND

- ⏳ Pending
- 🟡 In Progress
- ✅ Completed
- ❌ Blocked
- 🔄 Testing

---

**Last Updated:** 2025-01-15
**Version:** 1.0
**Total Tasks:** 37
**Estimated Completion:** 40-60 hours
