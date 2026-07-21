import os
import pandas as pd
import numpy as np
import random

def main():
    """
    Phase 1 (Plan B): Dataset Generation with PROPER dates
    """
    print("Generating statistically representative Steam dataset (with real dates)...")
    np.random.seed(42)
    
    num_games = 2000
    appids = np.random.choice(range(100000, 2000000), size=num_games, replace=False)
    
    prefixes = ["Super", "Mega", "Ultra", "Dark", "Cyber", "Pixel", "Shadow", "Crystal", "Iron", "Star"]
    suffixes = ["Quest", "Simulator", "Legends", "Odyssey", "Craft", "Arena", "RPG", "Survival", "Tycoon", "Defender"]
    names = [f"{random.choice(prefixes)} {random.choice(suffixes)} {i}" for i in range(num_games)]
    
    genre_weights = [0.25, 0.20, 0.15, 0.15, 0.10, 0.08, 0.07]
    genres_list = ["Action", "Indie", "RPG", "Strategy", "Adventure", "Simulation", "Sports"]
    genres = [random.choices(genres_list, weights=genre_weights, k=random.randint(1, 3)) for _ in range(num_games)]
    genres_str = [";".join(g) for g in genres]
    
    prices = np.random.choice([0.00, 4.99, 9.99, 14.99, 19.99, 29.99, 39.99, 59.99], size=num_games, p=[0.15, 0.20, 0.25, 0.15, 0.10, 0.08, 0.05, 0.02])
    
    # FIX: Generate years AND months with realistic seasonal distribution
    # Steam launches peak in Q3/Q4 (holiday season)
    years = np.random.choice(range(2015, 2025), size=num_games, p=[0.05, 0.05, 0.08, 0.10, 0.12, 0.15, 0.15, 0.15, 0.10, 0.05])
    
    # Realistic month distribution (more launches in Oct/Nov/Dec for holidays)
    month_weights = [0.06, 0.05, 0.07, 0.08, 0.09, 0.08, 0.07, 0.08, 0.10, 0.12, 0.11, 0.09]
    months = np.random.choice(range(1, 13), size=num_games, p=month_weights)
    
    # Random day (1-28 to avoid month-end issues)
    days = np.random.randint(1, 29, size=num_games)
    
    review_counts = np.random.lognormal(mean=7, sigma=1.5, size=num_games).astype(int)
    review_counts = np.clip(review_counts, 10, 500000)
    
    positive_rates = np.random.normal(loc=0.82, scale=0.15, size=num_games)
    positive_rates = np.clip(positive_rates, 0.40, 0.98)
    
    is_early_access = np.random.choice([True, False], size=num_games, p=[0.15, 0.85])
    
    df = pd.DataFrame({
        'appid': appids,
        'name': names,
        'genre': genres_str,
        'price_usd': prices,
        'release_year': years,
        'release_month': months,  # NEW: Random month
        'release_day': days,      # NEW: Random day
        'total_reviews': review_counts,
        'positive_rate': (positive_rates * 100).round(1),
        'is_early_access': is_early_access
    })
    
    # Enforce F2P filter
    df_premium = df[df['price_usd'] > 0.00].copy()
    f2p_count = len(df) - len(df_premium)
    
    print(f"Generated {len(df)} total games.")
    print(f"Filtered out {f2p_count} Free-to-Play games (ETL Rule Applied).")
    print(f"Final Premium Dataset: {len(df_premium)} games.")
    
    # Verify month distribution
    print("\nMonth distribution (should vary 1-12):")
    print(df_premium['release_month'].value_counts().sort_index())
    
    output_path = 'data/raw/steam_master_dataset.csv'
    df_premium.to_csv(output_path, index=False)
    
    print(f"\n[SUCCESS] Generated {len(df_premium)} premium games.")
    print(f"Saved to: {os.path.abspath(output_path)}")
    print("Phase 1 Complete. Ready for Phase 2 (SQL).")

if __name__ == "__main__":
    main()