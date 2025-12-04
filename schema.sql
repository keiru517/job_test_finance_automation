-- PostgreSQL Schema for Financial Data
-- Companies and Financial Statements

-- Companies table: stores company metadata
CREATE TABLE IF NOT EXISTS companies (
    company_id SERIAL PRIMARY KEY,
    ticker_symbol VARCHAR(10) UNIQUE NOT NULL,
    company_name VARCHAR(255) NOT NULL,
    sector VARCHAR(100),
    industry VARCHAR(100),
    country VARCHAR(100),
    exchange VARCHAR(50),
    currency VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Financial statements table: normalized financial data
-- Uses key-value pairs to handle varying metrics across statement types
CREATE TABLE IF NOT EXISTS financial_statements (
    statement_id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(company_id) ON DELETE CASCADE,
    statement_type VARCHAR(50) NOT NULL,  -- 'Income Statement', 'Balance Sheet', 'Cash Flow Statement'
    fiscal_date_ending DATE NOT NULL,
    fiscal_year INTEGER NOT NULL,
    metric_name VARCHAR(150) NOT NULL,  -- e.g., 'totalRevenue', 'netIncome', 'totalAssets'
    metric_value NUMERIC(20, 2),  -- Can handle large numbers with 2 decimal places
    currency VARCHAR(10),
    reported_currency VARCHAR(10),  -- Currency as reported in the API
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (company_id, fiscal_date_ending, statement_type, metric_name)
);

-- Indexes for efficient querying
CREATE INDEX IF NOT EXISTS idx_financial_statements_company_id ON financial_statements(company_id);
CREATE INDEX IF NOT EXISTS idx_financial_statements_statement_type ON financial_statements(statement_type);
CREATE INDEX IF NOT EXISTS idx_financial_statements_fiscal_year ON financial_statements(fiscal_year);
CREATE INDEX IF NOT EXISTS idx_financial_statements_metric_name ON financial_statements(metric_name);
CREATE INDEX IF NOT EXISTS idx_financial_statements_company_type_year ON financial_statements(company_id, statement_type, fiscal_year);

-- View for easy querying of key metrics
CREATE OR REPLACE VIEW key_metrics AS
SELECT 
    c.ticker_symbol,
    c.company_name,
    fs.statement_type,
    fs.fiscal_year,
    fs.fiscal_date_ending,
    fs.metric_name,
    fs.metric_value,
    fs.currency
FROM financial_statements fs
JOIN companies c ON fs.company_id = c.company_id
ORDER BY c.ticker_symbol, fs.fiscal_year DESC, fs.statement_type;

-- Common metrics view for quick access to important financial metrics
CREATE OR REPLACE VIEW common_metrics AS
SELECT 
    c.ticker_symbol,
    c.company_name,
    fs.fiscal_year,
    MAX(CASE WHEN fs.metric_name = 'totalRevenue' AND fs.statement_type = 'Income Statement' 
        THEN fs.metric_value END) AS total_revenue,
    MAX(CASE WHEN fs.metric_name = 'netIncome' AND fs.statement_type = 'Income Statement' 
        THEN fs.metric_value END) AS net_income,
    MAX(CASE WHEN fs.metric_name = 'totalAssets' AND fs.statement_type = 'Balance Sheet' 
        THEN fs.metric_value END) AS total_assets,
    MAX(CASE WHEN fs.metric_name = 'totalLiabilities' AND fs.statement_type = 'Balance Sheet' 
        THEN fs.metric_value END) AS total_liabilities,
    MAX(CASE WHEN fs.metric_name = 'operatingCashflow' AND fs.statement_type = 'Cash Flow Statement' 
        THEN fs.metric_value END) AS operating_cash_flow,
    MAX(CASE WHEN fs.metric_name = 'capitalExpenditures' AND fs.statement_type = 'Cash Flow Statement' 
        THEN fs.metric_value END) AS capital_expenditures
FROM financial_statements fs
JOIN companies c ON fs.company_id = c.company_id
GROUP BY c.ticker_symbol, c.company_name, fs.fiscal_year
ORDER BY c.ticker_symbol, fs.fiscal_year DESC;


