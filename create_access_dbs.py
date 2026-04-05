#!/usr/bin/env python3
"""Create Access databases for lead automation"""

from pathlib import Path
import pyodbc

def create_access_database(db_path):
    """Create an empty Access database"""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    if db_path.exists():
        print(f"Database already exists: {db_path}")
        return True
    
    try:
        # Using Access ODBC driver to create database
        driver = "Microsoft Access Driver (*.mdb, *.accdb)"
        connection_string = f"Driver={{{driver}}};DBQ={db_path};"
        conn = pyodbc.connect(connection_string)
        conn.close()
        print(f"✅ Created: {db_path}")
        return True
    except Exception as e:
        print(f"⚠️  Could not create {db_path}: {e}")
        print("   You may need to create the Access database manually:")
        print("   1. Open Microsoft Access")
        print("   2. Create a new blank database")
        print(f"   3. Save it as: {db_path}")
        return False

def main():
    lead_db = Path(r"D:\Automatisierungen\TestAutomatisierung\LeadDatabase\leads.accdb")
    keyword_db = Path(r"D:\Automatisierungen\TestAutomatisierung\KeywordDatabase\keywords.accdb")
    
    print("Creating Access databases...")
    create_access_database(lead_db)
    create_access_database(keyword_db)
    print("\nDone!")

if __name__ == "__main__":
    main()
