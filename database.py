"""
Database connection and operations for financial data
"""
import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values
from typing import Dict, List, Optional, Tuple
import os


class DatabaseManager:
    """Manages PostgreSQL database connections and operations"""
    
    def __init__(self, connection_string: Optional[str] = None):
        """
        Initialize database manager
        
        Args:
            connection_string: PostgreSQL connection string. If None, uses environment variables
        """
        if connection_string:
            self.conn_string = connection_string
        else:
            # Build connection string from environment variables
            self.conn_string = (
                f"host={os.getenv('DB_HOST', 'localhost')} "
                f"port={os.getenv('DB_PORT', '5432')} "
                f"dbname={os.getenv('DB_NAME', 'financial_data')} "
                f"user={os.getenv('DB_USER', 'postgres')} "
                f"password={os.getenv('DB_PASSWORD', 'postgres')}"
            )
        self.conn = None
    
    def connect(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(self.conn_string)
            return True
        except psycopg2.Error as e:
            print(f"Error connecting to database: {e}")
            return False
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def execute_sql_file(self, filepath: str):
        """Execute SQL commands from a file"""
        if not self.conn:
            self.connect()
        
        with open(filepath, 'r') as f:
            sql_script = f.read()
        
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql_script)
            self.conn.commit()
            cursor.close()
            print(f"Successfully executed SQL file: {filepath}")
            return True
        except psycopg2.Error as e:
            print(f"Error executing SQL file: {e}")
            self.conn.rollback()
            return False
    
    def insert_company(self, ticker: str, company_name: str, 
                      sector: Optional[str] = None, 
                      industry: Optional[str] = None,
                      country: Optional[str] = None,
                      exchange: Optional[str] = None,
                      currency: Optional[str] = None) -> Optional[int]:
        """
        Insert or update a company record
        
        Returns:
            company_id if successful, None otherwise
        """
        if not self.conn:
            self.connect()
        
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO companies (ticker_symbol, company_name, sector, industry, country, exchange, currency)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (ticker_symbol) 
                DO UPDATE SET 
                    company_name = EXCLUDED.company_name,
                    sector = COALESCE(EXCLUDED.sector, companies.sector),
                    industry = COALESCE(EXCLUDED.industry, companies.industry),
                    country = COALESCE(EXCLUDED.country, companies.country),
                    exchange = COALESCE(EXCLUDED.exchange, companies.exchange),
                    currency = COALESCE(EXCLUDED.currency, companies.currency),
                    updated_at = CURRENT_TIMESTAMP
                RETURNING company_id
            """, (ticker, company_name, sector, industry, country, exchange, currency))
            
            company_id = cursor.fetchone()[0]
            self.conn.commit()
            cursor.close()
            return company_id
        except psycopg2.Error as e:
            print(f"Error inserting company {ticker}: {e}")
            self.conn.rollback()
            return None
    
    def get_company_id(self, ticker: str) -> Optional[int]:
        """Get company_id by ticker symbol"""
        if not self.conn:
            self.connect()
        
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT company_id FROM companies WHERE ticker_symbol = %s", (ticker,))
            result = cursor.fetchone()
            cursor.close()
            return result[0] if result else None
        except psycopg2.Error as e:
            print(f"Error getting company_id for {ticker}: {e}")
            return None
    
    def insert_financial_statements(self, company_id: int, statement_type: str, 
                                   fiscal_date_ending: str, metrics: Dict[str, any],
                                   currency: Optional[str] = None) -> bool:
        """
        Insert financial statement metrics into database
        
        Args:
            company_id: Company ID
            statement_type: 'Income Statement', 'Balance Sheet', or 'Cash Flow Statement'
            fiscal_date_ending: Fiscal date ending (YYYY-MM-DD format)
            metrics: Dictionary of metric_name -> metric_value
            currency: Currency code
        
        Returns:
            True if successful, False otherwise
        """
        if not self.conn:
            self.connect()
        
        try:
            fiscal_year = int(fiscal_date_ending[:4])
            
            # Prepare data for bulk insert
            values = []
            for metric_name, metric_value in metrics.items():
                if metric_name in ['fiscalDateEnding', 'reportedCurrency']:
                    continue
                
                # Convert value to numeric, handling None and string numbers
                numeric_value = None
                if metric_value is not None and metric_value != 'None':
                    try:
                        numeric_value = float(str(metric_value).replace(',', ''))
                    except (ValueError, AttributeError):
                        numeric_value = None
                
                values.append((
                    company_id,
                    statement_type,
                    fiscal_date_ending,
                    fiscal_year,
                    metric_name,
                    numeric_value,
                    currency,
                    currency  # reported_currency
                ))
            
            if not values:
                return False
            
            cursor = self.conn.cursor()
            execute_values(
                cursor,
                """
                INSERT INTO financial_statements 
                    (company_id, statement_type, fiscal_date_ending, fiscal_year, 
                     metric_name, metric_value, currency, reported_currency)
                VALUES %s
                ON CONFLICT (company_id, fiscal_date_ending, statement_type, metric_name)
                DO UPDATE SET 
                    metric_value = EXCLUDED.metric_value,
                    currency = EXCLUDED.currency,
                    reported_currency = EXCLUDED.reported_currency
                """,
                values
            )
            self.conn.commit()
            cursor.close()
            return True
        except psycopg2.Error as e:
            print(f"Error inserting financial statements: {e}")
            self.conn.rollback()
            return False
    
    def get_financial_metrics(self, ticker: str, statement_type: str, 
                             fiscal_year: Optional[int] = None) -> List[Dict]:
        """
        Get financial metrics for a company
        
        Returns:
            List of dictionaries with metric_name and metric_value
        """
        if not self.conn:
            self.connect()
        
        try:
            cursor = self.conn.cursor()
            query = """
                SELECT metric_name, metric_value, fiscal_year, fiscal_date_ending
                FROM financial_statements fs
                JOIN companies c ON fs.company_id = c.company_id
                WHERE c.ticker_symbol = %s AND fs.statement_type = %s
            """
            params = [ticker, statement_type]
            
            if fiscal_year:
                query += " AND fs.fiscal_year = %s"
                params.append(fiscal_year)
            
            query += " ORDER BY fs.fiscal_year DESC, fs.metric_name"
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            cursor.close()
            
            return [
                {
                    'metric_name': row[0],
                    'metric_value': row[1],
                    'fiscal_year': row[2],
                    'fiscal_date_ending': row[3]
                }
                for row in results
            ]
        except psycopg2.Error as e:
            print(f"Error getting financial metrics: {e}")
            return []
    
    def get_metric_value(self, ticker: str, statement_type: str, 
                        metric_name: str, fiscal_year: int) -> Optional[float]:
        """Get a specific metric value"""
        if not self.conn:
            self.connect()
        
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT metric_value
                FROM financial_statements fs
                JOIN companies c ON fs.company_id = c.company_id
                WHERE c.ticker_symbol = %s 
                  AND fs.statement_type = %s
                  AND fs.metric_name = %s
                  AND fs.fiscal_year = %s
            """, (ticker, statement_type, metric_name, fiscal_year))
            
            result = cursor.fetchone()
            cursor.close()
            return result[0] if result else None
        except psycopg2.Error as e:
            print(f"Error getting metric value: {e}")
            return None


