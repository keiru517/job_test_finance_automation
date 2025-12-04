# WindBorne Finance Automation - Take-Home Assignment

A Python application that extracts financial data from Alpha Vantage API, stores it in PostgreSQL, and provides a Streamlit dashboard for analysis.

## 📋 Overview

This application fetches financial statements (Income Statement, Balance Sheet, Cash Flow) for three public companies:
- **TE Connectivity** (TEL)
- **Sensata Technologies** (ST)
- **DuPont de Nemours** (DD)

The system extracts the last 3 years of annual data, normalizes it into a PostgreSQL database, calculates key financial metrics, and provides visualizations through a Streamlit dashboard.

## 🏗️ Architecture

```
Alpha Vantage API → Data Extraction → Data Transformation → PostgreSQL → Financial Analysis → Streamlit Dashboard
```

## 📦 Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher (or Docker)
- Alpha Vantage API key ([Get one here](https://www.alphavantage.co/support/#api-key))

## 🚀 Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd 4job_test
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up PostgreSQL Database

#### Option A: Using Docker (Recommended)

```bash
# Start PostgreSQL container
docker run --name financial_db \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=financial_data \
  -p 5432:5432 \
  -d postgres:15

# Or use docker-compose
docker-compose up -d
```

#### Option B: Local PostgreSQL Installation

1. Install PostgreSQL on your system
2. Create a database:
```sql
CREATE DATABASE financial_data;
```

### 4. Configure Database Connection

Set environment variables or modify the connection string in `database.py`:

```bash
# Windows (PowerShell)
$env:DB_HOST="localhost"
$env:DB_PORT="5432"
$env:DB_NAME="financial_data"
$env:DB_USER="postgres"
$env:DB_PASSWORD="postgres"

# Linux/Mac
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=financial_data
export DB_USER=postgres
export DB_PASSWORD=postgres
```

### 5. Initialize Database Schema

```bash
# Connect to PostgreSQL and run schema.sql
psql -U postgres -d financial_data -f schema.sql

# Or use Python
python -c "from database import DatabaseManager; db = DatabaseManager(); db.connect(); db.execute_sql_file('schema.sql')"
```

### 6. Configure Alpha Vantage API Key

Edit `main.py` and replace the API key:

```python
API_KEY = "YOUR_API_KEY_HERE"  # Line 75
```

Or set as environment variable:

```bash
export ALPHA_VANTAGE_API_KEY="your_api_key_here"
```

## 📊 Usage

### Step 1: Extract and Load Data

Run the main pipeline to fetch data from Alpha Vantage API and store it in PostgreSQL:

```bash
python main.py
```

This will:
- Fetch Income Statements, Balance Sheets, and Cash Flow Statements for all 3 companies
- Extract the last 3 years of annual data
- Transform and normalize the data
- Store it in PostgreSQL

**Note:** The Alpha Vantage free tier has rate limits (5 calls/min, 25/day). The script includes 12-second delays between calls to respect these limits. The full run takes approximately 2-3 minutes.

### Step 2: Launch Dashboard

Start the Streamlit dashboard:

```bash
streamlit run dashboard.py
```

The dashboard will open in your browser at `http://localhost:8501`

## 📈 Features

### Part 1: Data Extraction
- Fetches financial statements from Alpha Vantage API
- Handles rate limiting and API errors
- Extracts last 3 years of annual data

### Part 2: Data Transformation
- Normalized PostgreSQL schema
- Companies table for metadata
- Financial statements table with key-value pairs for flexible metric storage
- Efficient indexing for fast queries

### Part 3: Financial Analysis & Visualizations
- **Profitability Metrics:**
  - Gross Margin %
  - Operating Margin %
  - Net Margin %

- **Liquidity Metrics:**
  - Current Ratio
  - Quick Ratio

- **Efficiency Metrics:**
  - Asset Turnover
  - Days Sales Outstanding

- **Growth Metrics:**
  - Revenue Year-over-Year %
  - Net Income Year-over-Year %

- **Interactive Dashboard:**
  - Line charts for trends
  - Bar charts for comparisons
  - Filterable by company and year
  - Summary tables

### Part 4: Productionization Guide
- Comprehensive guide on deploying to production
- n8n workflow automation
- Rate limit handling for 100+ companies
- Google Sheets integration strategies
- Monitoring and alerting recommendations

## 🗄️ Database Schema

### Companies Table
Stores company metadata:
- `company_id` (Primary Key)
- `ticker_symbol` (Unique)
- `company_name`
- `sector`, `industry`, `country`
- `currency`, `exchange`

### Financial Statements Table
Normalized financial data:
- `statement_id` (Primary Key)
- `company_id` (Foreign Key)
- `statement_type` (Income Statement, Balance Sheet, Cash Flow Statement)
- `fiscal_date_ending`, `fiscal_year`
- `metric_name`, `metric_value`
- `currency`, `reported_currency`

### Views
- `key_metrics`: Easy querying of all metrics
- `common_metrics`: Aggregated view of important metrics

## 🔍 Example Queries

### Get all metrics for a company
```sql
SELECT * FROM key_metrics 
WHERE ticker_symbol = 'TEL' 
ORDER BY fiscal_year DESC;
```

### Get revenue trends
```sql
SELECT fiscal_year, metric_value AS revenue
FROM financial_statements fs
JOIN companies c ON fs.company_id = c.company_id
WHERE c.ticker_symbol = 'TEL'
  AND fs.statement_type = 'Income Statement'
  AND fs.metric_name = 'totalRevenue'
ORDER BY fs.fiscal_year DESC;
```

### Get common metrics view
```sql
SELECT * FROM common_metrics
WHERE ticker_symbol = 'TEL'
ORDER BY fiscal_year DESC;
```

## 🧪 Testing

Test the data extraction:

```bash
# Test API connection
python -c "from main import AlphaVantageClient; client = AlphaVantageClient('demo'); print(client.get_income_statement('TEL'))"

# Test database connection
python -c "from database import DatabaseManager; db = DatabaseManager(); print('Connected!' if db.connect() else 'Failed')"
```

## 📁 Project Structure

```
4job_test/
├── main.py                 # Main data extraction and transformation pipeline
├── database.py            # Database connection and operations
├── financial_analysis.py  # Financial metrics calculations
├── dashboard.py           # Streamlit dashboard application
├── schema.sql             # PostgreSQL schema definition
├── requirements.txt       # Python dependencies
├── README.md              # This file
└── docker-compose.yml     # Docker setup for PostgreSQL (optional)
```

## 🚨 Error Handling

The application includes error handling for:
- API rate limits
- Network failures
- Database connection issues
- Missing or malformed data
- Invalid API responses

## 🔐 Security Notes

- Never commit API keys to version control
- Use environment variables for sensitive data
- Secure your PostgreSQL database with strong passwords
- Consider using connection pooling for production

## 📝 API Rate Limits

Alpha Vantage Free Tier:
- 5 API calls per minute
- 25 API calls per day

The script automatically handles rate limiting with delays between calls.

## 🎯 Future Enhancements

- Add quarterly data support
- Implement data validation and quality checks
- Add more financial metrics
- Create automated reports
- Add email notifications
- Implement caching for API responses

## 📄 License

This project is part of a take-home assignment for WindBorne Systems.

## 👤 Author

Created for WindBorne Junior Finance Automation Engineer position.

## 🔗 Links

- [Alpha Vantage API Documentation](https://www.alphavantage.co/documentation/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

## 📞 Support

For issues or questions, please refer to the code comments or create an issue in the repository.


