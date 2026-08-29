import pandas as pd
import numpy as np
from src.analysis import (
    get_incident_counts, get_casualty_totals, get_yearly_trends,
    get_region_statistics, get_country_statistics, get_attack_statistics,
    get_target_statistics, get_weapon_statistics, get_group_statistics,
    get_casualty_statistics, get_correlation_matrix
)

def run_tests():
    # Load sample
    try:
        df = pd.read_csv("data.csv")
    except Exception:
        df = pd.read_csv("globalterrorismdb_0718dist 2.csv", encoding="ISO-8859-1", low_memory=False)
        
    df = df.rename(columns={
        'iyear': 'year', 'region_txt': 'Region', 'country_txt': 'Country',
        'attacktype1_txt': 'AttackType', 'targtype1_txt': 'TargetType', 
        'weaptype1_txt': 'WeaponType', 'gname': 'Group_Name',
        'nkill': 'Killed', 'nwound': 'Wounded'
    })
    
    if 'Killed' in df.columns and 'Wounded' in df.columns:
        df['total_casualties'] = df['Killed'].fillna(0) + df['Wounded'].fillna(0)
        
    # Test 1: Total Incidents
    total_incidents = get_incident_counts(df)
    assert total_incidents == len(df), f"Expected {len(df)}, got {total_incidents}"
    print(f"Total Incidents: {total_incidents} - OK")
    
    # Test 2: Casualty Totals
    totals = get_casualty_totals(df)
    if 'Killed' in df.columns:
        assert np.isclose(totals['Killed'], df['Killed'].sum(skipna=True))
    print("Casualty Totals Match - OK")
    
    # Test 3: Yearly Trends reconcile
    yearly = get_yearly_trends(df)
    if not yearly.empty:
        assert yearly['Incident Count'].sum() == total_incidents
        if 'Fatalities' in yearly.columns and 'Killed' in df.columns:
            assert np.isclose(yearly['Fatalities'].sum(), df['Killed'].sum(skipna=True))
    print("Yearly Trends Reconcile - OK")
    
    # Test 4: Region Stats reconcile
    region = get_region_statistics(df)
    if not region.empty:
        assert region['Incident Count'].sum() == total_incidents
    print("Region Statistics Reconcile - OK")
    
    # Test 5: Attack Stats
    attack = get_attack_statistics(df)
    if not attack.empty:
        assert attack['Incident Count'].sum() == total_incidents
    print("Attack Statistics Reconcile - OK")
    
    # Check correlation
    corr = get_correlation_matrix(df)
    print("Correlation Matrix generated" if not corr.empty else "Correlation Empty")
    
    print("All tests passed successfully.")

if __name__ == "__main__":
    run_tests()
