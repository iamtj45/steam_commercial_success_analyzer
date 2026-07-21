import sqlite3
import pandas as pd
import os

def main():
    """
    Phase 5 Prep: Export optimized flat-file for Tableau Public.
    """
    # Get absolute path to project root
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Construct absolute paths
    db_path = os.path.join(project_root, 'data', 'processed', 'steam_data.db')
    output_path = os.path.join(project_root, 'report', 'tableau_master_data.csv')
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    print("Connecting to SQLite database...")
    print(f"Database path: {db_path}")
    
    # Verify database exists
    if not os.path.exists(db_path):
        print(f"❌ CRITICAL ERROR: Database not found at {db_path}")
        print("Did you run Phase 2? Check if 'data/processed/steam_data.db' exists.")
        return
    
    conn = sqlite3.connect(db_path)
    
    # We need a flat table: Game-level data with calculated metrics
    query = """
        SELECT 
            g.app_id,
            g.title,
            gen.genre_name,
            g.price_usd,
            CAST(SUBSTR(g.release_date, 6, 2) AS INTEGER) AS release_month,
            CAST(SUBSTR(g.release_date, 1, 4) AS INTEGER) AS release_year,
            g.total_reviews,
            r.positive_rate,
            -- Boxleiter Revenue Projection (Mid-Range x45 minus 30% Steam Fee)
            (g.total_reviews * 45 * 0.70) AS projected_revenue
        FROM games g
        JOIN game_genres_junction ggj ON g.app_id = ggj.app_id
        JOIN genres gen ON ggj.genre_id = gen.genre_id
        JOIN reviews r ON g.app_id = r.app_id
    """
    
    print("Executing export query...")
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # Save to CSV
    df.to_csv(output_path, index=False)
    
    print(f"\n✅ SUCCESS: Tableau-ready data exported to {output_path}")
    print(f"📊 Total rows: {len(df)}")
    print("Ready for Tableau Public import.")

if __name__ == "__main__":
    main()