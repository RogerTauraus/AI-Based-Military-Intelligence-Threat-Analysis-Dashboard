
import sys
import pandas as pd
import numpy as np

import streamlit as st
class DummySt:
    def cache_data(self, **kwargs):
        def decorator(func):
            return func
        return decorator
    def __getattr__(self, name):
        def dummy(*args, **kwargs):
            return None
        return dummy
sys.modules['streamlit'] = DummySt()

from src.data_loader import load_and_clean_gtd
from src.analysis import (
    get_incident_counts, get_casualty_totals, get_yearly_trends,
    get_region_statistics, get_country_statistics, get_attack_statistics,
    get_target_statistics, get_weapon_statistics, get_group_statistics,
    get_casualty_statistics, get_correlation_matrix, get_geographic_aggregation,
    get_casualty_scatter_aggregation
)

def run_qa():
    errors = []
    
    print("Testing Data Loader...")
    try:
        df, metrics = load_and_clean_gtd("globalterrorismdb_0718dist 2.csv")
        print(f"  Passed: Loaded {len(df)} rows.")
    except Exception as e:
        errors.append(f"Data loading failed: {e}")
        return errors
        
    print("Checking missing values handling...")
    if df['Killed'].lt(0).any():
        errors.append("Negative killed found (missing values not handled)")
    
    print("Testing Analysis Engine...")
    test_cases = [
        ("Full dataset", df),
        ("One-year filter", df[df['year'] == 2014] if 'year' in df.columns else df),
        ("One-region filter", df[df['Region'] == 'South Asia'] if 'Region' in df.columns else df),
        ("Zero records", df.iloc[0:0])
    ]
    
    for name, subset in test_cases:
        try:
            get_incident_counts(subset)
            get_casualty_totals(subset)
            get_yearly_trends(subset)
            get_region_statistics(subset)
            get_country_statistics(subset)
            get_attack_statistics(subset)
            get_target_statistics(subset)
            get_weapon_statistics(subset)
            get_group_statistics(subset)
            get_casualty_statistics(subset, 'Region')
            get_correlation_matrix(subset)
            get_geographic_aggregation(subset)
            get_casualty_scatter_aggregation(subset)
            print(f"  Passed: Analysis functions on {name}")
        except Exception as e:
            import traceback; traceback.print_exc(); errors.append(f"Analysis failed on {name}: {e}")
            
    print("Verifying No Infs in aggregations...")
    agg = get_attack_statistics(df)
    if agg.isin([np.inf, -np.inf]).any().any():
        errors.append("Infinite values found in aggregated stats")

    return errors

if __name__ == '__main__':
    errors = run_qa()
    if errors:
        print("FAILURES:")
        for e in errors:
            print(e)
        sys.exit(1)
    else:
        print("ALL QA TESTS PASSED.")
