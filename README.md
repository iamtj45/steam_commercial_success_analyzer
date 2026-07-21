# 🎮 Steam Commercial Success Analyzer

**End-to-end Data Engineering and Business Intelligence pipeline analyzing 2,000 premium Steam titles to optimize pricing strategies, launch windows, and revenue projections.**

---

## 📊 Live Tableau Dashboard

**[Click here to view the interactive dashboard](https://public.tableau.com/app/profile/abc.abc6813/viz/Steam_Commercial_Success_Analyzer/Dashboard1?publish=yes)**

The dashboard features:
- **Seasonal Launch Heatmap:** Optimal release windows by genre and month
- **Risk/Reward Quadrant:** Price vs. Positive Rating analysis with "Premium Sweet Spot" identification
- **Data Audit Portfolio:** Complete transparency with 3,000+ game records

---

##  Executive Summary

A non-technical, 1-page summary of findings and actionable recommendations for Product Managers and stakeholders is available in the [Executive_Summary.pdf](Executive_Summary.pdf) file.

**Key Findings:**
- Budget-tier games ($0-$10) generate 30% higher review volume
- Premium tier ($20-$40) maintains highest player sentiment (81.5%)
- Q4 launches show highest volume but increased market saturation

---

## ️ Engineering Notes: The "Micro-Fixes"

*This project was built with defensive engineering principles. The following architectural decisions were made to ensure data integrity and crash-proof UI:*

### 1. **Data Integrity (ETL Filtering)**
Skipped Free-to-Play, delisted, and region-locked games via an early success-flag check in Phase 1. This prevents massive outliers from skewing premium pricing metrics.

### 2. **SQL Robustness (NULL-Prevention)**
Sanitized SQL Window Functions with `COALESCE` (e.g., `SUM(COALESCE(total_reviews, 0))`) to prevent NULL-poisoning in market share calculations.

### 3. **Excel Error-Proofing (Graceful Degradation)**
Wrapped the backend `INDEX/MATCH` lookup engine in an `IFERROR` block. If a user selects a Genre/Price combo with insufficient market data, the UI displays "N/A" instead of crashing with a `#REF!` error.

 4. **Metric Standardization (Volume vs. Sentiment)**
Strictly separated `total_reviews` (used for Boxleiter volume multipliers) from `positive_rate` (used strictly for sentiment analysis). This prevents the common analytical error of conflating popularity with quality.

---

##  How to Run This Pipeline

### Prerequisites
```bash
pip install pandas openpyxl sqlite3


Execution Steps
Run the scripts in sequential order from the project root:
# Phase 1: Generate synthetic dataset
python src/01_generate_dataset.py

# Phase 2: Build SQLite database with Star Schema
python src/02_build_database.py

# Phase 2 (cont.): Verify SQL queries
python src/03_run_sql_queries.py

# Phase 3: Calculate medians and Boxleiter multipliers
python src/04_build_excel_matrix.py

# Phase 4: Build interactive Excel simulator
python src/05_generate_excel_tool.py

# Phase 5: Export data for Tableau
python src/06_prep_tableau_data.py

steam_commercial_success_analyzer/
├── data/
│   ├── raw/
│   │   └── steam_master_dataset.csv      # Generated dataset (2,000 games)
│   └── processed/
│       └── steam_data.db                 # SQLite database (Star Schema)
├── excel_tool/
│   ├── pricing_sensitivity_matrix.xlsx   # Phase 3 output
│   └── Steam_Launch_Simulator.xlsx       # Interactive Excel tool
── report/
│   └── tableau_master_data.csv           # Flattened data for Tableau
── sql_queries/
│   ├── 1_genre_market_share.sql
│   ├── 2_price_tier_elasticity.sql
│   ├── 3_annual_launch_cohorts.sql
│   ├── 4_early_access_sentiment.sql
│   └── 5_hidden_gems_index.sql
├── src/
│   ├── 01_generate_dataset.py            # Synthetic data generation
│   ├── 02_build_database.py              # Database architecture
│   ├── 03_run_sql_queries.py             # SQL verification
│   ├── 04_build_excel_matrix.py          # Statistical aggregation
│   ├── 05_generate_excel_tool.py         # Excel automation
│   ── 06_prep_tableau_data.py           # Tableau export
├── Executive_Summary.pdf                 # 1-page business summary
├── README.md                             # This file
└── requirements.txt                      # Python dependencies


