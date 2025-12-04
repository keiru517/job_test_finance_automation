"""
Setup script to initialize the database schema
"""
from database import DatabaseManager
import os


def setup_database():
    """Initialize database schema"""
    print("Setting up database...")
    
    db = DatabaseManager()
    
    if not db.connect():
        print("❌ Failed to connect to database.")
        print("\nPlease check your database configuration:")
        print("  - DB_HOST (default: localhost)")
        print("  - DB_PORT (default: 5432)")
        print("  - DB_NAME (default: financial_data)")
        print("  - DB_USER (default: postgres)")
        print("  - DB_PASSWORD (default: postgres)")
        return False
    
    print("✅ Connected to database")
    
    # Execute schema
    if db.execute_sql_file("schema.sql"):
        print("✅ Database schema initialized successfully")
        db.close()
        return True
    else:
        print("❌ Failed to initialize schema")
        db.close()
        return False


if __name__ == "__main__":
    setup_database()


