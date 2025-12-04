"""
WindBorne Finance Automation - Main Data Pipeline
Part 1: Data Extraction
Part 2: Data Transformation
"""
import requests
import time
import json
from typing import Dict, List, Optional
from database import DatabaseManager


# Part 1: Data Extraction
class AlphaVantageClient:
    """Client for fetching financial data from Alpha Vantage API"""
    
    BASE_URL = "https://www.alphavantage.co/query"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.session = requests.Session()
    
    def get_income_statement(self, symbol: str) -> Optional[Dict]:
        """Fetch income statement data"""
        return self._fetch_statement(symbol, "INCOME_STATEMENT")
    
    def get_balance_sheet(self, symbol: str) -> Optional[Dict]:
        """Fetch balance sheet data"""
        return self._fetch_statement(symbol, "BALANCE_SHEET")
    
    def get_cash_flow(self, symbol: str) -> Optional[Dict]:
        """Fetch cash flow statement data"""
        return self._fetch_statement(symbol, "CASH_FLOW")
    
    def _fetch_statement(self, symbol: str, function: str) -> Optional[Dict]:
        """Internal method to fetch any financial statement"""
        params = {
            "function": function,
            "symbol": symbol,
            "apikey": self.api_key
        }
        
        try:
            print(f"Fetching {function} for {symbol}...")
            response = self.session.get(self.BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Check for API errors
            if "Error Message" in data:
                print(f"Error: {data['Error Message']}")
                return None
            
            if "Note" in data:
                print(f"Note: {data['Note']} (Rate limit may have been reached)")
                return None
            
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"Request error for {symbol} {function}: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"JSON decode error for {symbol} {function}: {e}")
            return None


# Part 2: Data Transformation
class DataTransformer:
    """Transforms Alpha Vantage API responses into normalized database format"""
    
    STATEMENT_TYPE_MAP = {
        "INCOME_STATEMENT": "Income Statement",
        "BALANCE_SHEET": "Balance Sheet",
        "CASH_FLOW": "Cash Flow Statement"
    }
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def transform_and_store(self, symbol: str, api_function: str, api_data: Dict) -> bool:
        """
        Transform API response and store in database
        
        Args:
            symbol: Stock ticker symbol
            api_function: API function name (INCOME_STATEMENT, BALANCE_SHEET, CASH_FLOW)
            api_data: Raw API response data
        
        Returns:
            True if successful, False otherwise
        """
        if not api_data:
            return False
        
        statement_type = self.STATEMENT_TYPE_MAP.get(api_function)
        if not statement_type:
            print(f"Unknown statement type: {api_function}")
            return False
        
        # Get or create company record
        company_id = self.db.get_company_id(symbol)
        if not company_id:
            # Extract company info from API if available
            company_name = api_data.get("name", symbol)
            currency = api_data.get("reportedCurrency", "USD")
            company_id = self.db.insert_company(
                ticker=symbol,
                company_name=company_name,
                currency=currency
            )
            if not company_id:
                print(f"Failed to create company record for {symbol}")
                return False
        
        # Extract annual reports (last 3 years)
        annual_reports = api_data.get("annualReports", [])
        if not annual_reports:
            print(f"No annual reports found for {symbol} {statement_type}")
            return False
        
        # Process last 3 years
        recent_reports = annual_reports[:3]
        success_count = 0
        
        for report in recent_reports:
            fiscal_date_ending = report.get("fiscalDateEnding")
            if not fiscal_date_ending:
                continue
            
            currency = api_data.get("reportedCurrency", "USD")
            
            # Insert all metrics from the report
            success = self.db.insert_financial_statements(
                company_id=company_id,
                statement_type=statement_type,
                fiscal_date_ending=fiscal_date_ending,
                metrics=report,
                currency=currency
            )
            
            if success:
                success_count += 1
                print(f"  Stored {statement_type} for {fiscal_date_ending}")
            else:
                print(f"  Failed to store {statement_type} for {fiscal_date_ending}")
        
        return success_count > 0
    
    def extract_company_info(self, symbol: str, income_data: Dict) -> Dict:
        """Extract company metadata from API response"""
        return {
            "ticker": symbol,
            "name": income_data.get("name", symbol),
            "currency": income_data.get("reportedCurrency", "USD"),
            "exchange": income_data.get("exchange", None)
        }


def main():
    """Main pipeline: Extract, Transform, and Load financial data"""
    
    # Configuration
    import os
    API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "demo")  # Get from environment or use demo
    COMPANIES = ["TEL", "ST", "DD"]
    
    # Initialize clients
    api_client = AlphaVantageClient(api_key=API_KEY)
    db_manager = DatabaseManager()
    transformer = DataTransformer(db_manager)
    
    # Connect to database
    if not db_manager.connect():
        print("Failed to connect to database. Please check your connection settings.")
        return
    
    # Initialize schema if needed
    try:
        db_manager.execute_sql_file("schema.sql")
    except Exception as e:
        print(f"Note: Schema initialization: {e}")
    
    # Process each company
    for symbol in COMPANIES:
        print(f"\n{'='*60}")
        print(f"Processing: {symbol}")
        print(f"{'='*60}")
        
        # Fetch all three statement types
        statements = {
            "INCOME_STATEMENT": api_client.get_income_statement(symbol),
            "BALANCE_SHEET": api_client.get_balance_sheet(symbol),
            "CASH_FLOW": api_client.get_cash_flow(symbol)
        }
        
        # Transform and store each statement
        for api_function, data in statements.items():
            if data:
                transformer.transform_and_store(symbol, api_function, data)
            else:
                print(f"Failed to fetch {api_function} for {symbol}")
            
            # Rate limiting: 5 calls per minute = 12 seconds between calls
            time.sleep(12)
        
        print()
    
    # Close database connection
    db_manager.close()
    print("\nData extraction and transformation complete!")


if __name__ == "__main__":
    main()
