# Column mapping and configuration

import os

# Assuming globalterrorismdb_*.csv is the filename. Will be dynamically updated.
DATA_PATH = "data.csv" # placeholder

# Define a dictionary for column mapping. 
# Once the dataset is loaded, this will be validated against actual columns.
COLUMN_MAPPING = {
    'eventid': 'Event_ID',
    'iyear': 'Year',
    'imonth': 'Month',
    'iday': 'Day',
    'country': 'Country_ID',
    'country_txt': 'Country',
    'region': 'Region_ID',
    'region_txt': 'Region',
    'provstate': 'State',
    'city': 'City',
    'latitude': 'Latitude',
    'longitude': 'Longitude',
    'attacktype1': 'AttackType_ID',
    'attacktype1_txt': 'AttackType',
    'targtype1': 'TargetType_ID',
    'targtype1_txt': 'TargetType',
    'targsubtype1': 'TargetSubType_ID',
    'targsubtype1_txt': 'TargetSubType',
    'natlty1_txt': 'Target_Nationality',
    'gname': 'Group_Name',
    'weaptype1': 'WeaponType_ID',
    'weaptype1_txt': 'WeaponType',
    'weapsubtype1_txt': 'WeaponSubType',
    'success': 'Success',
    'suicide': 'Suicide',
    'nkill': 'Killed',
    'nkillter': 'Terrorists_Killed',
    'nwound': 'Wounded',
    'nwoundte': 'Terrorists_Wounded',
    'multiple': 'Multiple_Attack',
    'claimed': 'Claimed',
    'property': 'Property_Damage',
    'propextent': 'Property_Damage_Extent',
    'ishostkid': 'Hostage_Kidnapping',
    'nhostkid': 'Total_Hostages',
    'INT_LOG': 'Logistics_Int',
    'INT_IDEO': 'Ideology_Int',
    'INT_MISC': 'Misc_Int',
    'INT_ANY': 'Any_Int'
}

# The list of columns we actually want to load/use
SELECTED_COLUMNS = list(COLUMN_MAPPING.keys())
