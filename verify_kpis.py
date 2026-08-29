import pandas as pd
from src.data_loader import load_and_clean_gtd

def verify_kpis():
    print("Loading data...")
    df, metrics = load_and_clean_gtd('globalterrorismdb_0718dist 2.csv')
    
    print("\n--- MANUAL KPI VERIFICATION ---")
    
    total_incidents = len(df)
    print(f"Total Incidents: {total_incidents:,}")
    
    total_fatalities = df['Killed'].sum(skipna=True)
    print(f"Total Fatalities (Killed): {total_fatalities:,.0f}")
    
    total_injuries = df['Wounded'].sum(skipna=True)
    print(f"Total Injuries (Wounded): {total_injuries:,.0f}")
    
    total_casualties = df['total_casualties'].sum(skipna=True)
    print(f"Total Casualties: {total_casualties:,.0f}")
    
    countries_rep = df['Country'].nunique()
    print(f"Countries Represented: {countries_rep:,}")
    
    regions_rep = df['Region'].nunique()
    print(f"Regions Represented: {regions_rep:,}")
    
    successful = df['successful_incident'].sum()
    print(f"Successful Incidents: {successful:,}")
    
    suicide = df['suicide_incident'].sum()
    print(f"Suicide Incidents: {suicide:,}")

if __name__ == "__main__":
    verify_kpis()
