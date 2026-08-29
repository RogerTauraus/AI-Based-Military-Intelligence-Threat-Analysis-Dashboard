import pandas as pd
import numpy as np

def load_and_clean_gtd(df):
    """
    Cleans the loaded GTD dataset and creates derived fields.
    
    Decision on Casualties (nkill, nwound, etc.):
    Missing values (NaN) or -9 in GTD denote 'Unknown' casualties. 
    We will replace -9 with NaN to preserve the 'Unknown' status. We will NOT blindly replace NaN with 0, 
    as 0 implies 'confirmed no casualties', whereas NaN means 'unconfirmed/unknown'. 
    However, when calculating derived fields like total_casualties, we can treat them as 0 for the sake of addition,
    as long as both aren't NaN.
    """
    metrics = {
        'original_rows': len(df),
        'cleaned_rows': 0,
        'duplicates_removed': 0,
        'missing_summary': {}
    }
    
    # 1. Remove exact duplicate rows
    df_clean = df.drop_duplicates().copy()
    metrics['duplicates_removed'] = metrics['original_rows'] - len(df_clean)
    
    # Identify available columns
    cols = df_clean.columns

    # 2. Numeric Conversions
    numeric_cols = ['iyear', 'imonth', 'iday', 'nkill', 'nwound', 'nkillter', 'nwoundte', 'latitude', 'longitude']
    for col in numeric_cols:
        if col in cols:
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')

    # 3. Handle Geographic Variables
    if 'latitude' in cols:
        # Validate latitude (-90 to 90)
        df_clean.loc[~df_clean['latitude'].between(-90, 90), 'latitude'] = np.nan
    
    if 'longitude' in cols:
        # Validate longitude (-180 to 180)
        df_clean.loc[~df_clean['longitude'].between(-180, 180), 'longitude'] = np.nan
        
    # 4. Handle Missing Values in Casualties (-9 usually means unknown in GTD)
    casualty_cols = ['nkill', 'nwound', 'nkillter', 'nwoundte']
    for col in casualty_cols:
        if col in cols:
            df_clean.loc[df_clean[col] < 0, col] = np.nan

    # 5. Handle Categorical Missing Values
    # We fill missing strings with 'Unknown'
    string_cols = df_clean.select_dtypes(include=['object']).columns
    for col in string_cols:
        df_clean[col] = df_clean[col].fillna('Unknown')
        
    # 6. Create Derived Fields
    
    # incident_date, year, month_name, decade
    if all(c in cols for c in ['iyear', 'imonth', 'iday']):
        df_clean['year'] = df_clean['iyear']
        df_clean['decade'] = (df_clean['iyear'] // 10) * 10
        
        # Create a valid date, coercing errors (e.g., day 0 in GTD means unknown day)
        # GTD uses month=0 or day=0 for unknown. We replace 0 with 1 for date construction purposes, 
        # or we leave as NaT if it's completely invalid.
        temp_date = pd.DataFrame({
            'year': df_clean['iyear'],
            'month': df_clean['imonth'].replace(0, 1),
            'day': df_clean['iday'].replace(0, 1)
        })
        df_clean['incident_date'] = pd.to_datetime(temp_date, errors='coerce')
        df_clean['month_name'] = df_clean['incident_date'].dt.strftime('%B')
        
    # total_casualties
    if 'nkill' in cols and 'nwound' in cols:
        # sum of nkill and nwound. If both are NaN, total is NaN. If one is NaN, it acts as 0.
        df_clean['total_casualties'] = df_clean[['nkill', 'nwound']].sum(axis=1, min_count=1)
        
    # has_fatalities
    if 'nkill' in cols:
        df_clean['has_fatalities'] = (df_clean['nkill'] > 0)
        
    # has_injuries
    if 'nwound' in cols:
        df_clean['has_injuries'] = (df_clean['nwound'] > 0)
        
    # successful_incident
    if 'success' in cols:
        # success is 1/0
        df_clean['successful_incident'] = (df_clean['success'] == 1)
        
    # suicide_incident
    if 'suicide' in cols:
        df_clean['suicide_incident'] = (df_clean['suicide'] == 1)
        
    metrics['cleaned_rows'] = len(df_clean)
    metrics['missing_summary'] = df_clean.isnull().sum().to_dict()
    
    return df_clean, metrics

def check_required_columns(df, required_cols):
    """
    Validates if required columns are present.
    Returns a dictionary of boolean flags that can be used to disable features gracefully.
    """
    available_cols = set(df.columns)
    flags = {}
    for col in required_cols:
        flags[f'has_{col}'] = col in available_cols
    return flags
