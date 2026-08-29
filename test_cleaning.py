import sys
from src.data_loader import load_and_clean_gtd, check_feature_availability

def run_test():
    try:
        df_clean, metrics = load_and_clean_gtd("globalterrorismdb_0718dist 2.csv")
    except Exception as e:
        print(f"Error: {e}")
        print("Please ensure the CSV 'globalterrorismdb_0718dist 2.csv' is in this directory.")
        return

    print("\n--- GTD DATA CLEANING PIPELINE RESULTS ---")
    print(f"Original rows: {metrics['original_rows']}")
    print(f"Cleaned rows: {metrics['cleaned_rows']}")
    print(f"Duplicate rows removed: {metrics['duplicates_removed']}")
    
    print("\n--- DERIVED FIELDS CREATED ---")
    expected_derived = ['incident_date', 'year', 'month_name', 'decade', 
                        'total_casualties', 'has_fatalities', 'has_injuries', 
                        'successful_incident', 'suicide_incident']
    for field in expected_derived:
        if field in df_clean.columns:
            print(f"[x] {field}")
        else:
            print(f"[ ] {field} (Missing dependencies)")

    print("\n--- DATA QUALITY: MISSING VALUES SUMMARY ---")
    for col, missing_cnt in metrics['missing_summary'].items():
        if missing_cnt > 0:
            print(f"{col}: {missing_cnt} missing")

    print("\n--- AUTOMATED VALIDATION CHECK TEST ---")
    flags = check_feature_availability(df_clean, ['latitude', 'longitude', 'nkill'])
    for feature, is_available in flags.items():
        print(f"{feature}: {'ENABLED' if is_available else 'DISABLED (Missing Column)'}")

if __name__ == "__main__":
    run_test()
