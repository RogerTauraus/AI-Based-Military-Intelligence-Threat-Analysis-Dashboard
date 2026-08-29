import pandas as pd
import numpy as np
from src.chart_validation import validate_chart_data

def validate_df(df):
    """Ensure dataframe is valid and not empty."""
    if df is None or df.empty:
        return False
    return True

def get_incident_counts(df):
    """Return total number of incidents."""
    if not validate_df(df):
        return 0
    return len(df)

def get_casualty_totals(df):
    """Return dictionary of sum totals for casualty metrics."""
    totals = {
        'Killed': 0.0,
        'Wounded': 0.0,
        'Total_Casualties': 0.0,
        'Terrorists_Killed': 0.0,
        'Terrorists_Wounded': 0.0
    }
    if not validate_df(df):
        return totals
        
    if 'Killed' in df.columns:
        totals['Killed'] = df['Killed'].sum(skipna=True)
    if 'Wounded' in df.columns:
        totals['Wounded'] = df['Wounded'].sum(skipna=True)
    if 'total_casualties' in df.columns:
        totals['Total_Casualties'] = df['total_casualties'].sum(skipna=True)
    if 'Terrorists_Killed' in df.columns:
        totals['Terrorists_Killed'] = df['Terrorists_Killed'].sum(skipna=True)
    if 'Terrorists_Wounded' in df.columns:
        totals['Terrorists_Wounded'] = df['Terrorists_Wounded'].sum(skipna=True)
        
    return totals

def get_yearly_trends(df):
    """Group by year and calculate incident counts and casualty metrics."""
    if not validate_df(df) or 'year' not in df.columns:
        return pd.DataFrame()
        
    # Count incidents per year
    trend = df.groupby('year').size().reset_index(name='Incident Count')
    
    # Aggregate casualties if columns exist
    cas_agg = {}
    if 'Killed' in df.columns: cas_agg['Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
    if 'Wounded' in df.columns: cas_agg['Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
    if 'total_casualties' in df.columns: cas_agg['Total Casualties'] = pd.NamedAgg(column='total_casualties', aggfunc='sum')
    if 'Terrorists_Killed' in df.columns: cas_agg['Perpetrator Fatalities'] = pd.NamedAgg(column='Terrorists_Killed', aggfunc='sum')
    
    if cas_agg:
        cas_trend = df.groupby('year').agg(**cas_agg).reset_index()
        trend = pd.merge(trend, cas_trend, on='year', how='left')
        
    return validate_chart_data(trend, time_col='year')

def get_region_statistics(df):
    """Calculate incident counts and casualties by Region."""
    if not validate_df(df) or 'Region' not in df.columns:
        return pd.DataFrame()
        
    stats = df.groupby('Region').size().reset_index(name='Incident Count')
    
    cas_agg = {}
    if 'Killed' in df.columns: cas_agg['Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
    if 'Wounded' in df.columns: cas_agg['Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
    if 'total_casualties' in df.columns: cas_agg['Total Casualties'] = pd.NamedAgg(column='total_casualties', aggfunc='sum')
    
    if cas_agg:
        cas_stats = df.groupby('Region').agg(**cas_agg).reset_index()
        stats = pd.merge(stats, cas_stats, on='Region', how='left')
        
    stats = stats.sort_values('Incident Count', ascending=False)
    return validate_chart_data(stats, categorical_cols=['Region'])

def get_country_statistics(df):
    """Calculate incident counts and casualties by Country."""
    if not validate_df(df) or 'Country' not in df.columns:
        return pd.DataFrame()
        
    stats = df.groupby('Country').size().reset_index(name='Incident Count')
    
    cas_agg = {}
    if 'Killed' in df.columns: cas_agg['Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
    if 'Wounded' in df.columns: cas_agg['Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
    if 'total_casualties' in df.columns: cas_agg['Total Casualties'] = pd.NamedAgg(column='total_casualties', aggfunc='sum')
    
    if cas_agg:
        cas_stats = df.groupby('Country').agg(**cas_agg).reset_index()
        stats = pd.merge(stats, cas_stats, on='Country', how='left')
        
    stats = stats.sort_values('Incident Count', ascending=False)
    return validate_chart_data(stats, categorical_cols=['Country'])

def get_attack_statistics(df):
    """Calculate incident counts, casualties, and success rate by AttackType."""
    if not validate_df(df) or 'AttackType' not in df.columns:
        return pd.DataFrame()
        
    stats = df.groupby('AttackType').size().reset_index(name='Incident Count')
    
    agg_dict = {}
    if 'successful_incident' in df.columns:
        agg_dict['Successful Incidents'] = pd.NamedAgg(column='successful_incident', aggfunc='sum')
    if 'Killed' in df.columns:
        agg_dict['Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
    if 'Wounded' in df.columns:
        agg_dict['Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
    if 'total_casualties' in df.columns:
        agg_dict['Total Casualties'] = pd.NamedAgg(column='total_casualties', aggfunc='sum')
        
    if agg_dict:
        agg_stats = df.groupby('AttackType').agg(**agg_dict).reset_index()
        stats = pd.merge(stats, agg_stats, on='AttackType', how='left')
        
    if 'Successful Incidents' in stats.columns:
        stats['Success Rate (%)'] = (stats['Successful Incidents'] / stats['Incident Count'] * 100).round(2)
        
    stats = stats.sort_values('Incident Count', ascending=False)
    return validate_chart_data(stats, categorical_cols=['AttackType'])

def get_target_statistics(df):
    """Calculate incident counts and casualties by TargetType."""
    if not validate_df(df) or 'TargetType' not in df.columns:
        return pd.DataFrame()
        
    stats = df.groupby('TargetType').size().reset_index(name='Incident Count')
    
    cas_agg = {}
    if 'Killed' in df.columns: cas_agg['Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
    if 'Wounded' in df.columns: cas_agg['Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
    if 'total_casualties' in df.columns: cas_agg['Total Casualties'] = pd.NamedAgg(column='total_casualties', aggfunc='sum')
    
    if cas_agg:
        cas_stats = df.groupby('TargetType').agg(**cas_agg).reset_index()
        stats = pd.merge(stats, cas_stats, on='TargetType', how='left')
        
    stats = stats.sort_values('Incident Count', ascending=False)
    return validate_chart_data(stats, categorical_cols=['TargetType'])

def get_weapon_statistics(df):
    """Calculate frequency and casualties by WeaponType."""
    if not validate_df(df) or 'WeaponType' not in df.columns:
        return pd.DataFrame()
        
    stats = df.groupby('WeaponType').size().reset_index(name='Incident Count')
    
    cas_agg = {}
    if 'Killed' in df.columns: cas_agg['Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
    if 'Wounded' in df.columns: cas_agg['Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
    if 'total_casualties' in df.columns: cas_agg['Total Casualties'] = pd.NamedAgg(column='total_casualties', aggfunc='sum')
    
    if cas_agg:
        cas_stats = df.groupby('WeaponType').agg(**cas_agg).reset_index()
        stats = pd.merge(stats, cas_stats, on='WeaponType', how='left')
        
    stats = stats.sort_values('Incident Count', ascending=False)
    return validate_chart_data(stats, categorical_cols=['WeaponType'])

def get_group_statistics(df):
    """Calculate incident counts by Group_Name."""
    if not validate_df(df) or 'Group_Name' not in df.columns:
        return pd.DataFrame()
        
    stats = df.groupby('Group_Name').size().reset_index(name='Incident Count')
    stats = stats.sort_values('Incident Count', ascending=False)
    return validate_chart_data(stats, categorical_cols=['Group_Name'])

def get_casualty_statistics(df, group_col):
    """Group by a specified column and return mean and median casualty statistics."""
    if not validate_df(df) or group_col not in df.columns:
        return pd.DataFrame()
        
    agg_dict = {}
    if 'Killed' in df.columns:
        agg_dict['Average Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='mean')
        agg_dict['Median Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='median')
    if 'Wounded' in df.columns:
        agg_dict['Average Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='mean')
        agg_dict['Median Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='median')
    if 'total_casualties' in df.columns:
        agg_dict['Average Total Casualties'] = pd.NamedAgg(column='total_casualties', aggfunc='mean')
        
    if not agg_dict:
        return pd.DataFrame()
        
    stats = df.groupby(group_col).agg(**agg_dict).reset_index()
    # Add count as well
    counts = df.groupby(group_col).size().reset_index(name='Incident Count')
    stats = pd.merge(counts, stats, on=group_col, how='left')
    return validate_chart_data(stats, categorical_cols=[group_col])

def get_correlation_matrix(df, method='spearman'):
    """Calculate correlation matrix for appropriate numeric columns."""
    if not validate_df(df):
        return pd.DataFrame()
        
    candidate_vars = ['Killed', 'Wounded', 'total_casualties', 'Success', 'Suicide', 'Property_Damage']
    avail_vars = [v for v in candidate_vars if v in df.columns]
    
    if len(avail_vars) < 2:
        return pd.DataFrame()
        
    return df[avail_vars].corr(method=method)


def get_geographic_aggregation(df, round_decimals=1):
    """
    Aggregates geographic coordinates to prevent plotting 180k individual points,
    which freezes Plotly and the browser.
    """
    if not validate_df(df) or 'Latitude' not in df.columns or 'Longitude' not in df.columns:
        return pd.DataFrame()
        
    geo_df = df.dropna(subset=['Latitude', 'Longitude']).copy()
    if geo_df.empty:
        return pd.DataFrame()
        
    # Round coordinates to group proximate incidents
    geo_df['lat_r'] = geo_df['Latitude'].round(round_decimals)
    geo_df['lon_r'] = geo_df['Longitude'].round(round_decimals)
    
    agg = geo_df.groupby(['lat_r', 'lon_r']).size().reset_index(name='Incident Count')
    agg = agg.rename(columns={'lat_r': 'Latitude', 'lon_r': 'Longitude'})
    return agg

def get_casualty_scatter_aggregation(df):
    if not validate_df(df) or 'Killed' not in df.columns or 'Wounded' not in df.columns:
        return pd.DataFrame()
        
    agg = df.groupby(['Killed', 'Wounded']).size().reset_index(name='Incident Count')
    agg = agg.rename(columns={'Killed': 'Fatalities', 'Wounded': 'Injuries'})
    return agg
