import os
import glob
import pandas as pd
from src.config import COLUMN_MAPPING

def run_inspection():
    csv_files = glob.glob("*.csv")
    if not csv_files:
        print("ERROR: No CSV file found in the project directory.")
        return
    
    filepath = csv_files[0]
    print(f"Found CSV: {filepath}")
    
    print("Loading data for inspection (may take a moment)...")
    try:
        # Load everything to inspect
        df = pd.read_csv(filepath, encoding='ISO-8859-1', low_memory=False)
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return

    print("\n--- 1. DATASET SHAPE ---")
    print(df.shape)
    
    print("\n--- 2. IMPORTANT COLUMNS DISCOVERED ---")
    available_cols = set(df.columns)
    requested_cols = list(COLUMN_MAPPING.keys())
    found_cols = [c for c in requested_cols if c in available_cols]
    print(found_cols)
    
    print("\n--- 3. COLUMNS WITH SUBSTANTIAL MISSING DATA ---")
    missing_pct = (df.isnull().sum() / len(df)) * 100
    high_missing = missing_pct[missing_pct > 20].sort_values(ascending=False)
    print("Columns with >20% missing data:")
    print(high_missing)
    
    print("\n--- 4. COLUMNS SELECTED FOR ANALYSIS ---")
    print(found_cols)
    
    print("\n--- 5. COLUMNS EXCLUDED AND WHY ---")
    excluded = [c for c in available_cols if c not in found_cols]
    print(f"Excluded {len(excluded)} columns not in config.py COLUMN_MAPPING to optimize memory and focus on threat analysis.")

if __name__ == "__main__":
    run_inspection()
