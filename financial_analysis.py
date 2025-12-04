"""
Financial Analysis Module
Part 3: Calculate key financial metrics
"""
from typing import Dict, List, Optional
from database import DatabaseManager


class FinancialAnalyzer:
    """Calculates financial metrics from stored data"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def get_metric_value(self, ticker: str, statement_type: str, 
                        metric_name: str, fiscal_year: int) -> Optional[float]:
        """Helper to get a metric value"""
        return self.db.get_metric_value(ticker, statement_type, metric_name, fiscal_year)
    
    def calculate_profitability_metrics(self, ticker: str, fiscal_year: int) -> Dict[str, Optional[float]]:
        """
        Calculate profitability metrics:
        - Gross Margin %
        - Operating Margin %
        - Net Margin %
        """
        revenue = self.get_metric_value(ticker, "Income Statement", "totalRevenue", fiscal_year)
        gross_profit = self.get_metric_value(ticker, "Income Statement", "grossProfit", fiscal_year)
        operating_income = self.get_metric_value(ticker, "Income Statement", "operatingIncome", fiscal_year)
        net_income = self.get_metric_value(ticker, "Income Statement", "netIncome", fiscal_year)
        
        metrics = {}
        
        # Gross Margin % = (Gross Profit / Revenue) * 100
        if revenue and revenue != 0 and gross_profit:
            metrics["gross_margin_pct"] = (gross_profit / revenue) * 100
        else:
            metrics["gross_margin_pct"] = None
        
        # Operating Margin % = (Operating Income / Revenue) * 100
        if revenue and revenue != 0 and operating_income:
            metrics["operating_margin_pct"] = (operating_income / revenue) * 100
        else:
            metrics["operating_margin_pct"] = None
        
        # Net Margin % = (Net Income / Revenue) * 100
        if revenue and revenue != 0 and net_income:
            metrics["net_margin_pct"] = (net_income / revenue) * 100
        else:
            metrics["net_margin_pct"] = None
        
        return metrics
    
    def calculate_liquidity_metrics(self, ticker: str, fiscal_year: int) -> Dict[str, Optional[float]]:
        """
        Calculate liquidity metrics:
        - Current Ratio = Current Assets / Current Liabilities
        - Quick Ratio = (Current Assets - Inventory) / Current Liabilities
        """
        current_assets = self.get_metric_value(ticker, "Balance Sheet", "totalCurrentAssets", fiscal_year)
        current_liabilities = self.get_metric_value(ticker, "Balance Sheet", "totalCurrentLiabilities", fiscal_year)
        inventory = self.get_metric_value(ticker, "Balance Sheet", "inventory", fiscal_year)
        
        metrics = {}
        
        # Current Ratio
        if current_liabilities and current_liabilities != 0 and current_assets:
            metrics["current_ratio"] = current_assets / current_liabilities
        else:
            metrics["current_ratio"] = None
        
        # Quick Ratio (using inventory if available, otherwise assume 0)
        if current_liabilities and current_liabilities != 0:
            if current_assets:
                quick_assets = current_assets - (inventory if inventory else 0)
                metrics["quick_ratio"] = quick_assets / current_liabilities
            else:
                metrics["quick_ratio"] = None
        else:
            metrics["quick_ratio"] = None
        
        return metrics
    
    def calculate_efficiency_metrics(self, ticker: str, fiscal_year: int) -> Dict[str, Optional[float]]:
        """
        Calculate efficiency metrics:
        - Asset Turnover = Revenue / Total Assets
        - Days Sales Outstanding (if accounts receivable available)
        """
        revenue = self.get_metric_value(ticker, "Income Statement", "totalRevenue", fiscal_year)
        total_assets = self.get_metric_value(ticker, "Balance Sheet", "totalAssets", fiscal_year)
        accounts_receivable = self.get_metric_value(ticker, "Balance Sheet", "currentNetReceivables", fiscal_year)
        
        metrics = {}
        
        # Asset Turnover
        if total_assets and total_assets != 0 and revenue:
            metrics["asset_turnover"] = revenue / total_assets
        else:
            metrics["asset_turnover"] = None
        
        # Days Sales Outstanding = (Accounts Receivable / Revenue) * 365
        if revenue and revenue != 0 and accounts_receivable:
            metrics["days_sales_outstanding"] = (accounts_receivable / revenue) * 365
        else:
            metrics["days_sales_outstanding"] = None
        
        return metrics
    
    def calculate_growth_metrics(self, ticker: str, fiscal_year: int, 
                                 previous_year: int) -> Dict[str, Optional[float]]:
        """
        Calculate growth metrics:
        - Revenue YoY % = ((Current Year Revenue - Previous Year Revenue) / Previous Year Revenue) * 100
        - Net Income YoY % = ((Current Year Net Income - Previous Year Net Income) / Previous Year Net Income) * 100
        """
        current_revenue = self.get_metric_value(ticker, "Income Statement", "totalRevenue", fiscal_year)
        previous_revenue = self.get_metric_value(ticker, "Income Statement", "totalRevenue", previous_year)
        current_net_income = self.get_metric_value(ticker, "Income Statement", "netIncome", fiscal_year)
        previous_net_income = self.get_metric_value(ticker, "Income Statement", "netIncome", previous_year)
        
        metrics = {}
        
        # Revenue YoY %
        if previous_revenue and previous_revenue != 0 and current_revenue:
            metrics["revenue_yoy_pct"] = ((current_revenue - previous_revenue) / previous_revenue) * 100
        else:
            metrics["revenue_yoy_pct"] = None
        
        # Net Income YoY %
        if previous_net_income and previous_net_income != 0 and current_net_income:
            metrics["net_income_yoy_pct"] = ((current_net_income - previous_net_income) / previous_net_income) * 100
        else:
            metrics["net_income_yoy_pct"] = None
        
        return metrics
    
    def calculate_all_metrics(self, ticker: str, fiscal_years: List[int]) -> List[Dict]:
        """
        Calculate all metrics for a company across multiple years
        
        Returns:
            List of dictionaries with all calculated metrics per year
        """
        results = []
        
        for i, year in enumerate(fiscal_years):
            year_metrics = {
                "ticker": ticker,
                "fiscal_year": year,
                "profitability": self.calculate_profitability_metrics(ticker, year),
                "liquidity": self.calculate_liquidity_metrics(ticker, year),
                "efficiency": self.calculate_efficiency_metrics(ticker, year)
            }
            
            # Add growth metrics if we have previous year data
            if i > 0:
                previous_year = fiscal_years[i - 1]
                year_metrics["growth"] = self.calculate_growth_metrics(ticker, year, previous_year)
            else:
                year_metrics["growth"] = {
                    "revenue_yoy_pct": None,
                    "net_income_yoy_pct": None
                }
            
            results.append(year_metrics)
        
        return results
    
    def get_available_years(self, ticker: str) -> List[int]:
        """Get list of available fiscal years for a company"""
        metrics = self.db.get_financial_metrics(ticker, "Income Statement")
        years = sorted(set(m["fiscal_year"] for m in metrics if m["fiscal_year"]), reverse=True)
        return years[:3]  # Return last 3 years


