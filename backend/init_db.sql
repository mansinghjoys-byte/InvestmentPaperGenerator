-- Initialize database extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm"; -- For text search optimization

-- Create enum types
CREATE TYPE user_role AS ENUM ('user', 'admin');
CREATE TYPE report_status AS ENUM ('pending', 'processing', 'completed', 'failed');
CREATE TYPE input_type AS ENUM ('pitch_deck', 'manual', 'both');
CREATE TYPE recommendation_type AS ENUM ('strong_buy', 'buy', 'hold', 'pass', 'strong_pass');
CREATE TYPE check_status AS ENUM ('pass', 'warning', 'fail', 'not_applicable');
CREATE TYPE agent_status AS ENUM ('started', 'completed', 'failed');

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role user_role DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP WITH TIME ZONE
);

-- Create index on email for faster lookups
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

-- Create reports table
CREATE TABLE IF NOT EXISTS reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    company_name VARCHAR(255) NOT NULL,
    status report_status DEFAULT 'pending',
    input_type input_type NOT NULL,
    pitch_deck_url TEXT,
    website_url TEXT,
    manual_data JSONB,
    overall_score DECIMAL(4, 2),
    recommendation recommendation_type,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    processing_time_seconds INTEGER
);

-- Create indexes for reports
CREATE INDEX idx_reports_user_id ON reports(user_id);
CREATE INDEX idx_reports_status ON reports(status);
CREATE INDEX idx_reports_created_at ON reports(created_at DESC);
CREATE INDEX idx_reports_company_name ON reports USING gin(company_name gin_trgm_ops);

-- Create analysis_categories table
CREATE TABLE IF NOT EXISTS analysis_categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,
    category_name VARCHAR(100) NOT NULL,
    category_score DECIMAL(4, 2),
    total_checks INTEGER,
    passed_checks INTEGER,
    failed_checks INTEGER,
    warning_checks INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create index for faster category lookups
CREATE INDEX idx_analysis_categories_report_id ON analysis_categories(report_id);

-- Create analysis_checks table
CREATE TABLE IF NOT EXISTS analysis_checks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    category_id UUID NOT NULL REFERENCES analysis_categories(id) ON DELETE CASCADE,
    check_name VARCHAR(255) NOT NULL,
    check_description TEXT,
    status check_status NOT NULL,
    confidence_score DECIMAL(4, 2),
    findings TEXT,
    data_sources JSONB,
    recommendations TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create index for checks
CREATE INDEX idx_analysis_checks_category_id ON analysis_checks(category_id);
CREATE INDEX idx_analysis_checks_status ON analysis_checks(status);

-- Create agent_logs table
CREATE TABLE IF NOT EXISTS agent_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,
    agent_name VARCHAR(100) NOT NULL,
    task_description TEXT,
    status agent_status NOT NULL,
    input_data JSONB,
    output_data JSONB,
    error_message TEXT,
    execution_time_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create index for agent logs
CREATE INDEX idx_agent_logs_report_id ON agent_logs(report_id);
CREATE INDEX idx_agent_logs_agent_name ON agent_logs(agent_name);

-- Create admin_settings table
CREATE TABLE IF NOT EXISTS admin_settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    setting_key VARCHAR(100) UNIQUE NOT NULL,
    setting_value JSONB NOT NULL,
    description TEXT,
    updated_by UUID REFERENCES users(id),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create check_weights table
CREATE TABLE IF NOT EXISTS check_weights (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    category_name VARCHAR(100) NOT NULL,
    check_name VARCHAR(255) NOT NULL,
    weight DECIMAL(3, 2) DEFAULT 1.0,
    is_critical BOOLEAN DEFAULT FALSE,
    updated_by UUID REFERENCES users(id),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(category_name, check_name)
);

-- Create index for check weights
CREATE INDEX idx_check_weights_category ON check_weights(category_name);

-- Create api_usage table
CREATE TABLE IF NOT EXISTS api_usage (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    report_id UUID REFERENCES reports(id) ON DELETE CASCADE,
    api_provider VARCHAR(50) NOT NULL,
    api_endpoint VARCHAR(255),
    tokens_used INTEGER,
    cost_usd DECIMAL(10, 4),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create index for api usage
CREATE INDEX idx_api_usage_report_id ON api_usage(report_id);
CREATE INDEX idx_api_usage_created_at ON api_usage(created_at DESC);

-- Create trigger function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_reports_updated_at BEFORE UPDATE ON reports
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert default admin user (password: Admin@123)
INSERT INTO users (email, password_hash, full_name, role)
VALUES (
    'admin@investmentanalyzer.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5M3TKlmVNF/EK',
    'System Administrator',
    'admin'
) ON CONFLICT (email) DO NOTHING;

-- Insert default admin settings
INSERT INTO admin_settings (setting_key, setting_value, description)
VALUES 
    ('max_reports_per_user', '{"value": 100}', 'Maximum reports per user'),
    ('report_retention_days', '{"value": 365}', 'Report retention period in days'),
    ('enable_email_notifications', '{"value": true}', 'Enable email notifications'),
    ('parallel_agent_execution', '{"value": true}', 'Execute agents in parallel for faster processing'),
    ('max_concurrent_agents', '{"value": 5}', 'Maximum concurrent agent executions')
ON CONFLICT (setting_key) DO NOTHING;

-- Insert default check weights for all 150+ checks
-- Company Fundamentals (15 checks)
INSERT INTO check_weights (category_name, check_name, weight, is_critical) VALUES
    ('Company Fundamentals', 'Legal entity structure verification', 1.2, true),
    ('Company Fundamentals', 'Company registration validation', 1.2, true),
    ('Company Fundamentals', 'Cap table analysis', 1.5, false),
    ('Company Fundamentals', 'Funding history verification', 1.3, false),
    ('Company Fundamentals', 'Employee count validation', 0.8, false),
    ('Company Fundamentals', 'Office locations verification', 0.7, false),
    ('Company Fundamentals', 'Business model clarity', 1.5, true),
    ('Company Fundamentals', 'Mission statement alignment', 0.8, false),
    ('Company Fundamentals', 'IP/trademark status', 1.3, false),
    ('Company Fundamentals', 'Corporate governance', 1.2, false),
    ('Company Fundamentals', 'Founder background verification', 1.4, true),
    ('Company Fundamentals', 'Key personnel retention', 1.1, false),
    ('Company Fundamentals', 'Pivot history', 1.0, false),
    ('Company Fundamentals', 'Subsidiary relationships', 0.9, false),
    ('Company Fundamentals', 'Valuation trend analysis', 1.3, false)
ON CONFLICT (category_name, check_name) DO NOTHING;

-- Market Analysis (25 checks)
INSERT INTO check_weights (category_name, check_name, weight, is_critical) VALUES
    ('Market Analysis', 'TAM calculation validation', 1.5, true),
    ('Market Analysis', 'SAM realistic assessment', 1.4, true),
    ('Market Analysis', 'SOM achievability', 1.5, true),
    ('Market Analysis', 'Market growth rate verification', 1.3, false),
    ('Market Analysis', 'Geographic distribution', 1.0, false),
    ('Market Analysis', 'Market maturity stage', 1.2, false),
    ('Market Analysis', 'Regulatory environment impact', 1.3, false),
    ('Market Analysis', 'Market seasonality', 0.9, false),
    ('Market Analysis', 'Historical data consistency', 1.1, false),
    ('Market Analysis', 'Market concentration', 1.2, false),
    ('Market Analysis', 'Barrier to entry assessment', 1.4, false),
    ('Market Analysis', 'Market trends alignment', 1.3, false),
    ('Market Analysis', 'Demographic shifts', 1.0, false),
    ('Market Analysis', 'Technology adoption curves', 1.2, false),
    ('Market Analysis', 'Market saturation levels', 1.3, false),
    ('Market Analysis', 'Adjacent market opportunities', 1.1, false),
    ('Market Analysis', 'International expansion potential', 1.2, false),
    ('Market Analysis', 'B2B vs B2C dynamics', 1.1, false),
    ('Market Analysis', 'Enterprise vs SMB targeting', 1.1, false),
    ('Market Analysis', 'Vertical-specific nuances', 1.0, false),
    ('Market Analysis', 'Market timing assessment', 1.4, false),
    ('Market Analysis', 'Economic shock impact', 1.2, false),
    ('Market Analysis', 'Remote work trends', 0.9, false),
    ('Market Analysis', 'Cross-border accessibility', 1.0, false),
    ('Market Analysis', 'Market education level required', 1.1, false)
ON CONFLICT (category_name, check_name) DO NOTHING;

-- Competitive Landscape (20 checks)
INSERT INTO check_weights (category_name, check_name, weight, is_critical) VALUES
    ('Competitive Landscape', 'Direct competitor identification', 1.3, true),
    ('Competitive Landscape', 'Indirect competitor analysis', 1.2, false),
    ('Competitive Landscape', 'Competitor funding levels', 1.2, false),
    ('Competitive Landscape', 'Market share estimation', 1.3, false),
    ('Competitive Landscape', 'Competitive moat assessment', 1.5, true),
    ('Competitive Landscape', 'Product feature comparison', 1.2, false),
    ('Competitive Landscape', 'Pricing strategy comparison', 1.3, false),
    ('Competitive Landscape', 'Competitor growth rates', 1.2, false),
    ('Competitive Landscape', 'Recent M&A activity', 1.1, false),
    ('Competitive Landscape', 'Customer reviews analysis', 1.1, false),
    ('Competitive Landscape', 'Competitor team quality', 1.0, false),
    ('Competitive Landscape', 'Technology stack comparison', 1.1, false),
    ('Competitive Landscape', 'Patent landscape', 1.2, false),
    ('Competitive Landscape', 'GTM strategy comparison', 1.2, false),
    ('Competitive Landscape', 'Distribution channel comparison', 1.1, false),
    ('Competitive Landscape', 'Competitor churn rates', 1.2, false),
    ('Competitive Landscape', 'Competitive response time', 1.0, false),
    ('Competitive Landscape', 'White space identification', 1.4, false),
    ('Competitive Landscape', 'Competitive advantages validation', 1.4, true),
    ('Competitive Landscape', 'Future competitors assessment', 1.1, false)
ON CONFLICT (category_name, check_name) DO NOTHING;

-- Continue with other categories...
-- (Additional INSERT statements for remaining 110+ checks would go here)
-- For brevity, I'm showing the pattern. In production, all 150+ checks would be inserted.

-- Create function to calculate report scores
CREATE OR REPLACE FUNCTION calculate_report_score(report_uuid UUID)
RETURNS DECIMAL AS $$
DECLARE
    total_score DECIMAL := 0;
    category_count INTEGER := 0;
BEGIN
    SELECT 
        AVG(category_score),
        COUNT(*)
    INTO total_score, category_count
    FROM analysis_categories
    WHERE report_id = report_uuid;
    
    RETURN COALESCE(total_score, 0);
END;
$$ LANGUAGE plpgsql;

-- Grant permissions (optional, for multi-user PostgreSQL setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
