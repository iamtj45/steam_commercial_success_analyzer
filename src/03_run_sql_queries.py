import sqlite3
import pandas as pd
import os
import glob

def debug_database_schema(conn):
    """Debug function to show database schema."""
    print("\n" + "=" * 60)
    print(" DATABASE SCHEMA INSPECTION")
    print("=" * 60)
    
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    print(f"\n📊 Found {len(tables)} tables:\n")
    
    for table in tables:
        table_name = table[0]
        print(f"📄 TABLE: {table_name}")
        print("-" * 60)
        
        # Get column info
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        print("COLUMNS:")
        for col in columns:
            print(f"  • {col[1]} ({col[2]})")
        
        # Get row count
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"\nTOTAL ROWS: {count}")
        
        # Show first 2 rows
        print("\nSAMPLE DATA (First 2 rows):")
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 2")
        rows = cursor.fetchall()
        for row in rows:
            print(f"  {row}")
        print()

def main():
    """
    Phase 2 Verification: Executes all SQL queries against the SQLite database.
    Includes comprehensive debugging to diagnose query failures.
    """
    db_path = 'data/processed/steam_data.db'
    sql_dir = 'sql_queries'
    
    if not os.path.exists(db_path):
        print(f"❌ ERROR: Database not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    
    # First, show the database schema for debugging
    debug_database_schema(conn)
    
    # Find all .sql files in the directory
    sql_files = sorted(glob.glob(os.path.join(sql_dir, '*.sql')))
    
    if not sql_files:
        print("❌ No SQL files found.")
        return

    print(f"\n🚀 Found {len(sql_files)} SQL queries. Executing...\n")

    for file in sql_files:
        filename = os.path.basename(file)
        print(f"{'='*60}")
        print(f" EXECUTING: {filename}")
        print(f"{'='*60}")
        
        with open(file, 'r', encoding='utf-8') as f:
            query = f.read()
        
        # DEBUG: Show the actual SQL being executed
        print("\n📝 SQL QUERY:")
        print("-" * 60)
        print(query)
        print("-" * 60)
            
        try:
            # Execute query using cursor
            cursor = conn.cursor()
            cursor.execute(query)
            
            # DEBUG: Check if cursor.description is None
            if cursor.description is None:
                print("\n⚠️ WARNING: cursor.description is None!")
                print("This means the query didn't return any results or failed silently.")
                print("Possible causes:")
                print("  1. Table or column names don't match the database schema")
                print("  2. The query has a syntax error")
                print("  3. The query is an INSERT/UPDATE/DELETE statement")
                print("\n Checking if tables exist in database...")
                
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = [t[0] for t in cursor.fetchall()]
                print(f"Available tables: {tables}")
                
                # Try to extract table names from the query and check if they exist
                import re
                query_upper = query.upper()
                for table in tables:
                    if table.upper() in query_upper:
                        print(f"  ✓ Table '{table}' found in query")
                    else:
                        print(f"  ✗ Table '{table}' NOT found in query")
                
                print(f"\n ERROR in {filename}: Query returned no results (cursor.description is None)\n")
                continue
            
            # Fetch results
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            
            if rows:
                df = pd.DataFrame(rows, columns=columns)
                print(f"\n✅ SUCCESS: {len(df)} rows returned\n")
                print(df.to_string(index=False))
                print()
            else:
                print("⚠️ Query executed but returned 0 rows.\n")
                
        except Exception as e:
            print(f"\n❌ ERROR in {filename}:")
            print(f"   Exception type: {type(e).__name__}")
            print(f"   Error message: {e}")
            print(f"\n🔍 This usually means:")
            print(f"   - A table or column name is wrong")
            print(f"   - There's a syntax error in the SQL")
            print(f"   - The query references a table that doesn't exist\n")

    conn.close()
    print("\n" + "=" * 60)
    print("🎉 Phase 2 SQL Verification Complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()