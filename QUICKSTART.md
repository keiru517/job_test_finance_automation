# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Start PostgreSQL (Docker)
```bash
docker-compose up -d
```

Or use local PostgreSQL and update connection settings.

### Step 3: Initialize Database
```bash
python setup.py
```

### Step 4: Set API Key
```bash
# Windows PowerShell
$env:ALPHA_VANTAGE_API_KEY="your_api_key_here"

# Linux/Mac
export ALPHA_VANTAGE_API_KEY="your_api_key_here"
```

Or edit `main.py` line 75.

### Step 5: Run Data Pipeline
```bash
python main.py
```

### Step 6: Launch Dashboard
```bash
streamlit run dashboard.py
```

Open http://localhost:8501 in your browser.

## ✅ That's it!

Your financial data is now:
- ✅ Extracted from Alpha Vantage API
- ✅ Stored in PostgreSQL
- ✅ Analyzed with key metrics
- ✅ Visualized in the dashboard

## 📊 What You'll See

The dashboard includes:
- **Profitability Metrics**: Gross, Operating, and Net Margins
- **Liquidity Metrics**: Current and Quick Ratios
- **Efficiency Metrics**: Asset Turnover, Days Sales Outstanding
- **Growth Metrics**: Revenue and Net Income YoY %

Plus a comprehensive **Productionization Guide** explaining how to deploy this to production.

## 🐛 Troubleshooting

**Database connection failed?**
- Check PostgreSQL is running: `docker ps`
- Verify connection settings match your setup

**API rate limit?**
- Wait 12 seconds between calls (already handled)
- Free tier: 5 calls/min, 25/day

**No data in dashboard?**
- Make sure you ran `python main.py` first
- Check database has data: `SELECT COUNT(*) FROM financial_statements;`

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check the Productionization Guide in the dashboard (Tab 4)
- Explore the database schema in `schema.sql`


