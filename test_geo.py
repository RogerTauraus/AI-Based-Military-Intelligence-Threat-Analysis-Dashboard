import pandas as pd
from src.data_loader import load_and_clean_gtd

def run_geo_test():
    print("Loading data...")
    df, _ = load_and_clean_gtd('globalterrorismdb_0718dist 2.csv')
    
    print("\n--- SECTION A: REGION ANALYSIS TEST ---")
    regions = df['Region'].value_counts().head(3)
    print("Top 3 Regions by Incidents:")
    print(regions)
    
    print("\n--- SECTION B: COUNTRY ANALYSIS TEST ---")
    countries = df['Country'].value_counts().head(5)
    print("Top 5 Countries by Incidents:")
    print(countries)
    
    print("\n--- SECTION C: COUNTRY CASUALTIES TEST ---")
    fatalities = df.groupby('Country')['Killed'].sum(skipna=True).nlargest(5)
    print("Top 5 Countries by Fatalities:")
    print(fatalities)
    
    print("\n--- SECTION D: GEOGRAPHIC MAP TEST ---")
    has_coords = 'Latitude' in df.columns and 'Longitude' in df.columns
    if has_coords:
        valid = df.dropna(subset=['Latitude', 'Longitude'])
        missing = len(df) - len(valid)
        print(f"Valid Coordinates: {len(valid):,}")
        print(f"Missing Coordinates: {missing:,}")
    else:
        print("Coordinates missing entirely.")
        
    print("\n--- SECTION E: REGIONAL TREND TEST ---")
    if 'Region' in df.columns and 'year' in df.columns:
        mena = df[(df['Region'] == 'Middle East & North Africa') & (df['year'] == 2014)]
        print(f"Incidents in Middle East & North Africa (2014): {len(mena):,}")

if __name__ == "__main__":
    run_geo_test()
