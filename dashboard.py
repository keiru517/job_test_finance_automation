"""
Streamlit Dashboard for Financial Analysis
Part 3: Visualizations and Part 4: Explainers
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from database import DatabaseManager
from financial_analysis import FinancialAnalyzer
import os


# Page configuration
st.set_page_config(
    page_title="Financial Analysis Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database connection
@st.cache_resource
def init_database():
    """Initialize database connection"""
    return DatabaseManager()

@st.cache_data(ttl=3600)
def load_data():
    """Load financial data from database"""
    db = init_database()
    if not db.connect():
        return None, None
    
    analyzer = FinancialAnalyzer(db)
    
    companies = ["TEL", "ST", "DD"]
    all_metrics = []
    
    for ticker in companies:
        years = analyzer.get_available_years(ticker)
        if years:
            metrics = analyzer.calculate_all_metrics(ticker, years)
            all_metrics.extend(metrics)
    
    db.close()
    
    # Convert to DataFrame for easier manipulation
    df_list = []
    for m in all_metrics:
        row = {
            "Ticker": m["ticker"],
            "Year": m["fiscal_year"],
            "Gross Margin %": m["profitability"].get("gross_margin_pct"),
            "Operating Margin %": m["profitability"].get("operating_margin_pct"),
            "Net Margin %": m["profitability"].get("net_margin_pct"),
            "Current Ratio": m["liquidity"].get("current_ratio"),
            "Quick Ratio": m["liquidity"].get("quick_ratio"),
            "Asset Turnover": m["efficiency"].get("asset_turnover"),
            "Days Sales Outstanding": m["efficiency"].get("days_sales_outstanding"),
            "Revenue YoY %": m["growth"].get("revenue_yoy_pct"),
            "Net Income YoY %": m["growth"].get("net_income_yoy_pct")
        }
        df_list.append(row)
    
    df = pd.DataFrame(df_list)
    
    # Get company names
    if db.connect():
        company_info = {}
        for ticker in companies:
            company_id = db.get_company_id(ticker)
            if company_id and db.conn:
                # Get company name from database
                cursor = db.conn.cursor()
                cursor.execute("SELECT company_name FROM companies WHERE ticker_symbol = %s", (ticker,))
                result = cursor.fetchone()
                if result:
                    company_info[ticker] = result[0]
                cursor.close()
        db.close()
    else:
        company_info = {}
    
    return df, company_info


def main():
    st.title("📊 Financial Analysis Dashboard")
    st.markdown("**WindBorne Finance Automation - Financial Metrics Analysis**")
    
    # Load data
    df, company_info = load_data()
    
    if df is None or df.empty:
        st.error("No data available. Please run the data extraction pipeline first.")
        st.info("Run `python main.py` to fetch and store financial data.")
        return
    
    # Sidebar filters
    st.sidebar.header("Filters")
    
    # Company filter
    companies = df["Ticker"].unique()
    selected_companies = st.sidebar.multiselect(
        "Select Companies",
        options=companies,
        default=companies
    )
    
    # Year filter
    years = sorted(df["Year"].unique(), reverse=True)
    selected_years = st.sidebar.multiselect(
        "Select Years",
        options=years,
        default=years[:3]  # Default to last 3 years
    )
    
    # Filter data
    filtered_df = df[
        (df["Ticker"].isin(selected_companies)) &
        (df["Year"].isin(selected_years))
    ]
    
    if filtered_df.empty:
        st.warning("No data available for selected filters.")
        return
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Profitability Metrics",
        "💧 Liquidity Metrics",
        "⚡ Efficiency & Growth",
        "📋 Productionization Guide"
    ])
    
    with tab1:
        st.header("Profitability Metrics")
        
        # Gross Margin
        fig1 = px.line(
            filtered_df,
            x="Year",
            y="Gross Margin %",
            color="Ticker",
            markers=True,
            title="Gross Margin % Over Time",
            labels={"Gross Margin %": "Gross Margin (%)", "Year": "Fiscal Year"}
        )
        fig1.update_layout(height=400)
        st.plotly_chart(fig1, use_container_width=True)
        
        # Operating Margin
        fig2 = px.line(
            filtered_df,
            x="Year",
            y="Operating Margin %",
            color="Ticker",
            markers=True,
            title="Operating Margin % Over Time",
            labels={"Operating Margin %": "Operating Margin (%)", "Year": "Fiscal Year"}
        )
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True)
        
        # Net Margin
        fig3 = px.line(
            filtered_df,
            x="Year",
            y="Net Margin %",
            color="Ticker",
            markers=True,
            title="Net Margin % Over Time",
            labels={"Net Margin %": "Net Margin (%)", "Year": "Fiscal Year"}
        )
        fig3.update_layout(height=400)
        st.plotly_chart(fig3, use_container_width=True)
        
        # Combined profitability chart
        fig4 = go.Figure()
        for ticker in selected_companies:
            ticker_df = filtered_df[filtered_df["Ticker"] == ticker].sort_values("Year")
            fig4.add_trace(go.Scatter(
                x=ticker_df["Year"],
                y=ticker_df["Gross Margin %"],
                mode='lines+markers',
                name=f"{ticker} - Gross Margin",
                line=dict(dash='solid')
            ))
            fig4.add_trace(go.Scatter(
                x=ticker_df["Year"],
                y=ticker_df["Operating Margin %"],
                mode='lines+markers',
                name=f"{ticker} - Operating Margin",
                line=dict(dash='dash')
            ))
            fig4.add_trace(go.Scatter(
                x=ticker_df["Year"],
                y=ticker_df["Net Margin %"],
                mode='lines+markers',
                name=f"{ticker} - Net Margin",
                line=dict(dash='dot')
            ))
        
        fig4.update_layout(
            title="All Profitability Margins Comparison",
            xaxis_title="Fiscal Year",
            yaxis_title="Margin (%)",
            height=500
        )
        st.plotly_chart(fig4, use_container_width=True)
    
    with tab2:
        st.header("Liquidity Metrics")
        
        # Current Ratio
        fig1 = px.bar(
            filtered_df,
            x="Year",
            y="Current Ratio",
            color="Ticker",
            barmode="group",
            title="Current Ratio by Company and Year",
            labels={"Current Ratio": "Current Ratio", "Year": "Fiscal Year"}
        )
        fig1.update_layout(height=400)
        st.plotly_chart(fig1, use_container_width=True)
        
        # Quick Ratio
        fig2 = px.bar(
            filtered_df,
            x="Year",
            y="Quick Ratio",
            color="Ticker",
            barmode="group",
            title="Quick Ratio by Company and Year",
            labels={"Quick Ratio": "Quick Ratio", "Year": "Fiscal Year"}
        )
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True)
        
        # Combined liquidity comparison
        fig3 = go.Figure()
        for ticker in selected_companies:
            ticker_df = filtered_df[filtered_df["Ticker"] == ticker].sort_values("Year")
            fig3.add_trace(go.Scatter(
                x=ticker_df["Year"],
                y=ticker_df["Current Ratio"],
                mode='lines+markers',
                name=f"{ticker} - Current Ratio"
            ))
            fig3.add_trace(go.Scatter(
                x=ticker_df["Year"],
                y=ticker_df["Quick Ratio"],
                mode='lines+markers',
                name=f"{ticker} - Quick Ratio",
                line=dict(dash='dash')
            ))
        
        fig3.update_layout(
            title="Liquidity Ratios Comparison",
            xaxis_title="Fiscal Year",
            yaxis_title="Ratio",
            height=500
        )
        st.plotly_chart(fig3, use_container_width=True)
    
    with tab3:
        st.header("Efficiency & Growth Metrics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Asset Turnover
            fig1 = px.line(
                filtered_df,
                x="Year",
                y="Asset Turnover",
                color="Ticker",
                markers=True,
                title="Asset Turnover Over Time",
                labels={"Asset Turnover": "Asset Turnover", "Year": "Fiscal Year"}
            )
            fig1.update_layout(height=400)
            st.plotly_chart(fig1, use_container_width=True)
            
            # Days Sales Outstanding
            fig2 = px.line(
                filtered_df,
                x="Year",
                y="Days Sales Outstanding",
                color="Ticker",
                markers=True,
                title="Days Sales Outstanding Over Time",
                labels={"Days Sales Outstanding": "Days", "Year": "Fiscal Year"}
            )
            fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)
        
        with col2:
            # Revenue Growth
            fig3 = px.bar(
                filtered_df,
                x="Year",
                y="Revenue YoY %",
                color="Ticker",
                barmode="group",
                title="Revenue Year-over-Year Growth %",
                labels={"Revenue YoY %": "Growth (%)", "Year": "Fiscal Year"}
            )
            fig3.update_layout(height=400)
            st.plotly_chart(fig3, use_container_width=True)
            
            # Net Income Growth
            fig4 = px.bar(
                filtered_df,
                x="Year",
                y="Net Income YoY %",
                color="Ticker",
                barmode="group",
                title="Net Income Year-over-Year Growth %",
                labels={"Net Income YoY %": "Growth (%)", "Year": "Fiscal Year"}
            )
            fig4.update_layout(height=400)
            st.plotly_chart(fig4, use_container_width=True)
        
        # Summary table
        st.subheader("Summary Table")
        summary_df = filtered_df.set_index(["Ticker", "Year"])
        st.dataframe(summary_df, use_container_width=True)
    
    with tab4:
        st.header("📋 Productionization Guide")
        st.markdown("""
        ## How to Productionize This Pipeline
        
        This section explains how to deploy this financial data pipeline to production using:
        - **n8n** (workflow automation)
        - **PostgreSQL** (running in Docker)
        - **Google Sheets** (for executive analysis)
        - **Alpha Vantage API** (5 calls/min, 25/day limit)
        """)
        
        st.subheader("1. Monthly Scheduling")
        st.markdown("""
        **Recommended Approach: n8n Workflow with Cron Trigger**
        
        Use n8n's Cron node to schedule monthly execution:
        
        ```
        Workflow:
        1. Cron Trigger (1st of each month at 2 AM)
        2. Execute Command (run Python script)
           - Command: python /app/main.py
           - Working Directory: /app
        3. Error Handler (if step 2 fails)
           - Send alert to Slack/Email
        4. Success Notification
           - Log completion to monitoring system
        ```
        
        **Alternative: System Cron Job**
        
        ```bash
        # Add to crontab
        0 2 1 * * cd /app && /usr/bin/python3 main.py >> /var/log/finance_pipeline.log 2>&1
        ```
        
        **Why n8n?**
        - Visual workflow management
        - Built-in error handling and retries
        - Easy integration with other systems
        - Better observability than cron
        """)
        
        st.subheader("2. Handling API Rate Limits for 100 Companies")
        st.markdown("""
        **Challenge:** 100 companies × 3 statements = 300 API calls, but limit is 25/day
        
        **Solution: Distributed Execution Over Multiple Days**
        
        ```python
        # Pseudo-code for rate limit handling
        COMPANIES = [100 companies]
        STATEMENTS_PER_COMPANY = 3
        TOTAL_CALLS_NEEDED = 300
        DAILY_LIMIT = 25
        DAYS_NEEDED = ceil(300 / 25) = 12 days
        
        # Strategy:
        1. Batch companies into daily groups (25 calls / 3 statements = ~8 companies/day)
        2. Use n8n workflow that runs daily
        3. Track progress in database (last_updated timestamp per company)
        4. Only fetch companies that haven't been updated in current month
        
        # Implementation:
        - Add 'last_fetched' column to companies table
        - Daily workflow checks which companies need updates
        - Processes up to 8 companies per day
        - Spreads load evenly across month
        ```
        
        **Additional Optimizations:**
        - **Caching:** Store API responses for 30 days to avoid re-fetching
        - **Priority Queue:** Update high-priority companies first
        - **Parallel Processing:** Use multiple API keys (if available) with load balancing
        - **Webhook Notifications:** Alert when rate limit is approaching
        """)
        
        st.subheader("3. Google Sheets Integration")
        st.markdown("""
        **Recommended Approach: Export to CSV → Google Sheets Import**
        
        **Option A: Direct PostgreSQL → Google Sheets (via n8n)**
        - **Pros:**
          - Real-time data sync
          - Automated updates
          - No manual intervention
        - **Cons:**
          - Requires Google Sheets API setup
          - More complex error handling
          - Potential rate limits on Google Sheets API
        
        **Option B: PostgreSQL → BigQuery → Google Sheets**
        - **Pros:**
          - BigQuery handles large datasets efficiently
          - Native Google Sheets integration
          - Better for complex queries
          - Can handle historical data analysis
        - **Cons:**
          - Additional infrastructure cost
          - More setup complexity
        
        **Option C: PostgreSQL → CSV Export → Manual Import**
        - **Pros:**
          - Simple implementation
          - No API dependencies
          - Execs have full control
        - **Cons:**
          - Manual process
          - Not real-time
          - Risk of human error
        
        **Recommended Implementation (Option A with n8n):**
        
        ```
        n8n Workflow:
        1. Execute SQL Query (PostgreSQL)
           - Query: SELECT * FROM common_metrics ORDER BY ticker_symbol, fiscal_year DESC
        2. Format Data (Transform to Google Sheets format)
        3. Google Sheets: Update Sheet
           - Spreadsheet ID: [exec_sheet_id]
           - Range: 'Financial Data!A1'
           - Values: [formatted data]
        4. Schedule: Run after main data pipeline completes
        ```
        
        **Why This Approach?**
        - Automated and reliable
        - Execs get fresh data automatically
        - Can set up multiple sheets for different views
        - Easy to add data validation and formatting
        """)
        
        st.subheader("4. Monitoring & Alerting")
        st.markdown("""
        **What Breaks First:**
        
        1. **API Rate Limits** (Most Common)
           - Detection: Monitor API response for "Note" field indicating rate limit
           - Alert: Immediate notification to operations team
           - Mitigation: Implement exponential backoff, queue system
        
        2. **Database Connection Issues**
           - Detection: Connection timeout errors, connection pool exhaustion
           - Alert: Database monitoring dashboard
           - Mitigation: Connection pooling, retry logic, failover
        
        3. **Data Quality Issues**
           - Detection: Missing required fields, unexpected null values, negative values where not expected
           - Alert: Data validation pipeline flags anomalies
           - Mitigation: Data validation rules, fallback to previous period
        
        4. **Schema Changes in API**
           - Detection: Missing expected fields in API response
           - Alert: Schema validation errors
           - Mitigation: Version API responses, maintain backward compatibility
        
        **Monitoring Implementation:**
        
        ```python
        # Add to main.py
        def validate_data_quality(data, expected_fields):
            missing_fields = [f for f in expected_fields if f not in data]
            if missing_fields:
                send_alert(f"Missing fields: {missing_fields}")
                return False
            return True
        
        def check_rate_limit(response):
            if "Note" in response:
                send_alert("API rate limit reached!")
                return True
            return False
        
        def monitor_pipeline_health():
            # Check database connectivity
            # Check API availability
            # Check data freshness
            # Check data completeness
            pass
        ```
        
        **Alert Channels:**
        - **Slack:** Real-time notifications for critical errors
        - **Email:** Daily summary reports
        - **Dashboard:** Real-time monitoring dashboard (Grafana/Datadog)
        - **PagerDuty:** For critical production issues
        
        **Key Metrics to Monitor:**
        - API call success rate
        - Data freshness (last update timestamp)
        - Missing data percentage
        - Pipeline execution time
        - Database query performance
        """)
        
        st.subheader("5. Architecture Diagram")
        st.markdown("""
        ```
        ┌─────────────┐
        │   n8n       │─── Cron Trigger (Monthly)
        │  Workflow   │
        └──────┬──────┘
               │
               ▼
        ┌─────────────┐
        │  Python     │─── Fetch from Alpha Vantage API
        │  Pipeline   │    (with rate limiting)
        └──────┬──────┘
               │
               ▼
        ┌─────────────┐
        │ PostgreSQL  │─── Store normalized data
        │  (Docker)   │
        └──────┬──────┘
               │
               ├──► Google Sheets (via n8n)
               │
               └──► Monitoring Dashboard
        ```
        """)
        
        st.info("""
        **Production Checklist:**
        - [ ] Set up PostgreSQL in Docker with persistent volumes
        - [ ] Configure n8n workflow with error handling
        - [ ] Implement rate limiting and queuing system
        - [ ] Set up monitoring and alerting
        - [ ] Create Google Sheets integration
        - [ ] Document runbooks for common issues
        - [ ] Set up backup and recovery procedures
        """)

if __name__ == "__main__":
    main()

