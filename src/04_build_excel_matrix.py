import sqlite3
import pandas as pd
import os

def main():
    """
    Phase 3: Python Statistical Aggregation Matrix
    Calculates Median review volumes and applies Boxleiter Multipliers for the Excel Simulator.
    """
    db_path = 'data/processed/steam_data.db'
    output_path = 'excel_tool/pricing_sensitivity_matrix.xlsx'
    
    # Ensure output directory exists
    os.makedirs('excel_tool', exist_ok=True)

    if not os.path.exists(db_path):
        print(f"CRITICAL ERROR: Database not found at {db_path}")
        return

    print("Connecting to SQLite database...")
    conn = sqlite3.connect(db_path)

    # 1. Data Pull: Join games, genres, and reviews.
    # We pull raw data and let Pandas handle the binning and math.
    query = """
        SELECT 
            gen.genre_name, 
            g.price_usd, 
            g.total_reviews
        FROM games g
        JOIN game_genres_junction ggj ON g.app_id = ggj.app_id
        JOIN genres gen ON ggj.genre_id = gen.genre_id
        JOIN reviews r ON g.app_id = r.app_id
    """
    
    print("Executing aggregation query...")
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("CRITICAL ERROR: Query returned no data.")
        return

    # 2. Price Tier Binning (Cleaner than SQL CASE WHEN for continuous variables)
    # Bins: 0-10, 10-20, 20-40, 40+
    bins = [0, 10, 20, 40, 1000]
    labels = ['Budget ($0-$10)', 'Standard ($10-$20)', 'Premium ($20-$40)', 'Ultra ($40+)']
    df['price_tier'] = pd.cut(df['price_usd'], bins=bins, labels=labels, right=True)

    # 3. Median Calculation
    # Group by Genre and Price Tier, then calculate the true Median (immune to outliers).
    print("Calculating Median review volumes...")
    matrix = df.groupby(['genre_name', 'price_tier'])['total_reviews'].median().reset_index()
    
    # Rename for clarity in the final Excel sheet
    matrix.rename(columns={'total_reviews': 'median_reviews'}, inplace=True)

    # 4. Apply Boxleiter Sensitivity Ranges (Revenue Projections)
    # Boxleiter formula: Median Reviews * Multiplier = Estimated Gross Revenue
    print("Applying Boxleiter Multipliers (x30, x45, x60)...")
    matrix['conservative_revenue (x30)'] = matrix['median_reviews'] * 30
    matrix['mid_range_revenue (x45)'] = matrix['median_reviews'] * 45
    matrix['aggressive_revenue (x60)'] = matrix['median_reviews'] * 60

    # Round currency columns for clean Excel formatting
    currency_cols = ['conservative_revenue (x30)', 'mid_range_revenue (x45)', 'aggressive_revenue (x60)']
    matrix[currency_cols] = matrix[currency_cols].round(2)

    # 5. Export to Excel
    matrix.to_excel(output_path, index=False, sheet_name='Pricing_Matrix')
    
    print(f"\n✅ SUCCESS: Matrix saved to {output_path}")
    print(f"📊 Total unique combinations generated: {len(matrix)}")
    
    print("\n--- Sample of the Matrix (First 10 Rows) ---")
    print(matrix.head(10).to_string(index=False))
    print("\nPhase 3 Complete. Ready for Phase 4 (Excel Risk Simulator).")

if __name__ == "__main__":
    main()