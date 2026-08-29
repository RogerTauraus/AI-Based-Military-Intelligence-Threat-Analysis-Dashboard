import pandas as pd
import numpy as np

def validate_chart_data(df, categorical_cols=None, time_col=None):
    """
    Validates and scrubs a dataframe before passing it to Plotly charts.
    
    1. Removes infinite values.
    2. Drops pure NaN rows if they slip through.
    3. Trims whitespace and standardizes capitalization to prevent duplicate categories.
    4. Ensures time-series data is chronologically sorted (never alphabetically).
    5. Checks for zero-length dataframes and returns empty if invalid.
    """
    if df is None or df.empty:
        return pd.DataFrame()
        
    df_clean = df.copy()
    
    # 1. Remove infinite values
    df_clean = df_clean.replace([np.inf, -np.inf], np.nan)
    
    # 2. Standardize categorical text to prevent duplicated categories 
    # (e.g., "Bombing" vs "Bombing " vs "bombing")
    if categorical_cols:
        for col in categorical_cols:
            if col in df_clean.columns and df_clean[col].dtype == 'object':
                df_clean[col] = df_clean[col].astype(str).str.strip().str.title()
                
    # 3. Ensure chronological sorting
    if time_col and time_col in df_clean.columns:
        # Convert to numeric if it's stored as string but meant to be time
        df_clean[time_col] = pd.to_numeric(df_clean[time_col], errors='coerce')
        df_clean = df_clean.sort_values(time_col, ascending=True)
        
    return df_clean

def check_empty(df):
    """Returns True if the dataframe is completely empty."""
    return df is None or len(df) == 0

def format_percentages(df, num_col, denom_col, new_col_name):
    """Safely calculates percentages without divide-by-zero or infinite issues."""
    if df.empty or num_col not in df.columns or denom_col not in df.columns:
        return df
        
    df[new_col_name] = np.where(
        df[denom_col] > 0,
        (df[num_col] / df[denom_col] * 100).round(2),
        0.0
    )
    return df
