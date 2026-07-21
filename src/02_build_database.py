import os
import sqlite3
import pandas as pd

def main():
    """
    Phase 2: Database Architecture & Production ETL
    Now uses ACTUAL release dates from Phase 1 (with random months)
    """
    db_path = 'data/processed/steam_data.db'
    csv_path = 'data/raw/steam_master_dataset.csv'
    
    os.makedirs('data/processed', exist_ok=True)
    
    if os.path.exists(db_path):
        os.remove(db_path)
        print("Cleared existing database for fresh build.")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("Creating Star Schema tables...")
    
    cursor.executescript('''
        CREATE TABLE games (
            app_id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            price_usd REAL NOT NULL,
            release_date TEXT NOT NULL,
            total_reviews INTEGER DEFAULT 0,
            is_early_access INTEGER DEFAULT 0
        );

        CREATE TABLE genres (
            genre_id TEXT PRIMARY KEY,
            genre_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE game_genres_junction (
            app_id INTEGER,
            genre_id TEXT,
            PRIMARY KEY (app_id, genre_id),
            FOREIGN KEY (app_id) REFERENCES games(app_id) ON DELETE CASCADE,
            FOREIGN KEY (genre_id) REFERENCES genres(genre_id) ON DELETE CASCADE
        );

        CREATE TABLE reviews (
            app_id INTEGER PRIMARY KEY,
            positive_count INTEGER DEFAULT 0,
            negative_count INTEGER DEFAULT 0,
            positive_rate REAL DEFAULT 0.0,
            FOREIGN KEY (app_id) REFERENCES games(app_id) ON DELETE CASCADE
        );
    ''')

    print(f"Reading source data from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    print(f"Ingesting {len(df)} premium games into 'games' table...")
    for _, row in df.iterrows():
        # FIX: Use actual month and day from Phase 1
        year = int(row['release_year'])
        month = int(row['release_month']) if 'release_month' in row else 1
        day = int(row['release_day']) if 'release_day' in row else 1
        
        # Format as proper date string (YYYY-MM-DD)
        release_date = f"{year}-{month:02d}-{day:02d}"
        
        is_early_access = 1 if row['is_early_access'] == True else 0
        
        cursor.execute('''
            INSERT OR IGNORE INTO games (app_id, title, price_usd, release_date, total_reviews, is_early_access)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (int(row['appid']), row['name'], float(row['price_usd']), release_date, int(row['total_reviews']), is_early_access))

    print("Normalizing genres into dimension and junction tables...")
    genre_counter = 1
    genre_map = {}
    
    for _, row in df.iterrows():
        raw_genres = str(row['genre']).split(';')
        for g_name in raw_genres:
            g_name = g_name.strip()
            if not g_name:
                continue
                
            if g_name not in genre_map:
                genre_id = f"G{genre_counter:03d}"
                genre_map[g_name] = genre_id
                cursor.execute('''
                    INSERT OR IGNORE INTO genres (genre_id, genre_name) VALUES (?, ?)
                ''', (genre_id, g_name))
                genre_counter += 1
                
            cursor.execute('''
                INSERT OR IGNORE INTO game_genres_junction (app_id, genre_id) 
                VALUES (?, ?)
            ''', (int(row['appid']), genre_map[g_name]))

    print("Populating 'reviews' table with synthesized metrics...")
    for _, row in df.iterrows():
        total = int(row['total_reviews'])
        rate = float(row['positive_rate']) / 100.0
        
        positive = int(round(total * rate))
        negative = total - positive
        
        calc_rate = positive / (positive + negative) if (positive + negative) > 0 else 0.0
        
        cursor.execute('''
            INSERT OR IGNORE INTO reviews (app_id, positive_count, negative_count, positive_rate)
            VALUES (?, ?, ?, ?)
        ''', (int(row['appid']), positive, negative, round(calc_rate, 4)))

    conn.commit()
    
    print("\n--- Database Build Validation ---")
    for table in ['games', 'genres', 'game_genres_junction', 'reviews']:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"Table '{table}': {count} rows")
    
    # Verify month distribution in database
    print("\n--- Verifying Month Distribution in Database ---")
    cursor.execute("""
        SELECT CAST(SUBSTR(release_date, 6, 2) AS INTEGER) as month, COUNT(*) as count
        FROM games 
        GROUP BY month 
        ORDER BY month
    """)
    months = cursor.fetchall()
    for month, count in months:
        print(f"Month {month:02d}: {count} games")
        
    conn.close()
    print("\n[SUCCESS] Phase 2 Database Architecture Complete. steam_data.db is ready for SQL queries.")

if __name__ == "__main__":
    main()