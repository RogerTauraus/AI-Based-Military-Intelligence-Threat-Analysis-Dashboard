import pandas as pd
import numpy as np
import os
import glob
from src.config import COLUMN_MAPPING

import streamlit as st

@st.cache_data(show_spinner="Loading and cleaning GTD dataset...")
def load_and_clean_gtd(filepath=None):
    """
    Loads the actual GTD CSV and cleans it according to the pipeline rules.
    """
    if filepath is None:
        csv_files = glob.glob("*.csv")
        if not csv_files:
            raise FileNotFoundError("No CSV file found in the project directory.")
        filepath = csv_files[0]
        
    print(f"Loading dataset: {filepath}")
    
    # 1. Load the actual GTD CSV safely
    # Read just a few rows to get columns first
    sample_df = pd.read_csv(filepath, encoding='ISO-8859-1', nrows=5, low_memory=False)
    available_cols = set(sample_df.columns)
    
    # In this phase, we'll try to load all columns that are in our COLUMN_MAPPING
    requested_cols = list(COLUMN_MAPPING.keys())
    valid_cols = [col for col in requested_cols if col in available_cols]
    
    # We must preserve eventid as unique incident identifier. Ensure it's in the list.
    if 'eventid' not in valid_cols and 'eventid' in available_cols:
        valid_cols.append('eventid')
        
    # Read the full dataset with valid columns
    df = pd.read_csv(filepath, encoding='ISO-8859-1', usecols=valid_cols, low_memory=False)
    
    metrics = {
        'original_rows': len(df),
        'cleaned_rows': 0,
        'duplicates_removed': 0,
        'missing_summary': {}
    }
    
    # 2. Preserve eventid (already loaded above)
    # Remove exact duplicate rows
    df_clean = df.drop_duplicates().copy()
    metrics['duplicates_removed'] = metrics['original_rows'] - len(df_clean)
    
    cols = df_clean.columns

    # 3. Numeric Conversions
    numeric_cols = ['iyear', 'imonth', 'iday', 'nkill', 'nwound', 'nkillter', 'nwoundte', 'latitude', 'longitude']
    for col in numeric_cols:
        if col in cols:
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')

    # 4. Handle Geographic Variables
    if 'latitude' in cols:
        # Validate latitude (-90 to 90)
        df_clean.loc[~df_clean['latitude'].between(-90, 90), 'latitude'] = np.nan
    
    if 'longitude' in cols:
        # Validate longitude (-180 to 180)
        df_clean.loc[~df_clean['longitude'].between(-180, 180), 'longitude'] = np.nan
        
    # 5. Handle Missing Values in Casualties
    # GTD uses -9 or -99 for unknown. We replace them with NaN to preserve 'Unknown' status.
    # Decision: We will NOT blindly replace NaN with 0, as 0 implies 'confirmed no casualties',
    # whereas NaN means 'unconfirmed/unknown'. Derived total_casualties will handle the sum gracefully.
    casualty_cols = ['nkill', 'nwound', 'nkillter', 'nwoundte']
    for col in casualty_cols:
        if col in cols:
            df_clean.loc[df_clean[col] < 0, col] = np.nan

    # 6. Handle Categorical Missing Values
    # We fill missing strings with 'Unknown' where appropriate
    string_cols = df_clean.select_dtypes(include=['object']).columns
    for col in string_cols:
        df_clean[col] = df_clean[col].fillna('Unknown')
        
    # 7. Create Derived Fields
    # incident_date, year, month_name, decade
    if all(c in cols for c in ['iyear', 'imonth', 'iday']):
        df_clean['year'] = df_clean['iyear']
        df_clean['decade'] = (df_clean['iyear'] // 10) * 10
        
        # GTD uses month=0 or day=0 for unknown. Replace 0 with 1 for date construction purposes
        temp_date = pd.DataFrame({
            'year': df_clean['iyear'],
            'month': df_clean['imonth'].replace(0, 1),
            'day': df_clean['iday'].replace(0, 1)
        })
        df_clean['incident_date'] = pd.to_datetime(temp_date, errors='coerce')
        df_clean['month_name'] = df_clean['incident_date'].dt.strftime('%B')
        
    # total_casualties
    if 'nkill' in cols and 'nwound' in cols:
        # sum of nkill and nwound. If both are NaN, total is NaN. If one is NaN, acts as 0.
        df_clean['total_casualties'] = df_clean[['nkill', 'nwound']].sum(axis=1, min_count=1)
        
    # has_fatalities
    if 'nkill' in cols:
        df_clean['has_fatalities'] = (df_clean['nkill'] > 0)
        
    # has_injuries
    if 'nwound' in cols:
        df_clean['has_injuries'] = (df_clean['nwound'] > 0)
        
    # successful_incident
    if 'success' in cols:
        df_clean['successful_incident'] = (df_clean['success'] == 1)
        
    # suicide_incident
    if 'suicide' in cols:
        df_clean['suicide_incident'] = (df_clean['suicide'] == 1)
        
    metrics['cleaned_rows'] = len(df_clean)
    metrics['missing_summary'] = df_clean.isnull().sum().to_dict()
    
    # Rename columns based on config to match expected Dashboard variables
    rename_map = {c: COLUMN_MAPPING[c] for c in valid_cols if c in COLUMN_MAPPING}
    df_clean.rename(columns=rename_map, inplace=True)
    
    return df_clean, metrics

def check_feature_availability(df, required_cols):
    """
    Automated validation checks to ensure we don't crash on missing optional columns.
    Returns a dictionary of boolean flags.
    """
    available_cols = set(df.columns)
    flags = {}
    for col in required_cols:
        flags[f'has_{col}'] = col in available_cols
    return flags
