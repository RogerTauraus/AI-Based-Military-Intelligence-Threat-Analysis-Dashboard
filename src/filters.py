import streamlit as st
import pandas as pd

def get_filtered_dataframe(df):
    """
    Renders sidebar filters dynamically based on available columns in df
    and returns a filtered copy of the dataframe.
    """
    st.sidebar.header("Global Filters")
    
    # Initialize session state for filters if resetting
    if st.sidebar.button("Reset Filters"):
        for key in st.session_state.keys():
            if key.startswith('filter_'):
                del st.session_state[key]
        # Streamlit rerun to clear UI state
        st.rerun()

    # Create a copy so we don't mutate original
    filtered_df = df.copy()

    # Define potential filters and their corresponding columns in the DataFrame
    # Using the mapped names from config.py
    filter_configs = [
        {"label": "Year", "col": "year", "type": "slider"},
        {"label": "Region", "col": "Region", "type": "multiselect"},
        {"label": "Country", "col": "Country", "type": "multiselect"},
        {"label": "Attack Type", "col": "AttackType", "type": "multiselect"},
        {"label": "Target Type", "col": "TargetType", "type": "multiselect"},
        {"label": "Weapon Type", "col": "WeaponType", "type": "multiselect"},
        {"label": "Success", "col": "successful_incident", "type": "multiselect_bool"},
        {"label": "Suicide", "col": "suicide_incident", "type": "multiselect_bool"}
    ]

    for config in filter_configs:
        col = config["col"]
        label = config["label"]
        filter_type = config["type"]
        state_key = f"filter_{col}"

        # Only render filter if the column exists in the dataset
        if col in filtered_df.columns:
            if filter_type == "slider":
                min_val = int(filtered_df[col].min())
                max_val = int(filtered_df[col].max())
                
                # If all years are NaN or min/max are the same, skip or handle safely
                if pd.isna(min_val) or pd.isna(max_val):
                    continue
                    
                selected_range = st.sidebar.slider(
                    label,
                    min_value=min_val,
                    max_value=max_val,
                    value=(min_val, max_val),
                    key=state_key
                )
                filtered_df = filtered_df[
                    (filtered_df[col] >= selected_range[0]) & 
                    (filtered_df[col] <= selected_range[1])
                ]
                
            elif filter_type == "multiselect":
                unique_vals = sorted([v for v in filtered_df[col].unique() if pd.notna(v)])
                selected_vals = st.sidebar.multiselect(
                    label,
                    options=unique_vals,
                    default=[],
                    key=state_key
                )
                if selected_vals:
                    filtered_df = filtered_df[filtered_df[col].isin(selected_vals)]
                    
            elif filter_type == "multiselect_bool":
                options = ["Yes", "No"]
                selected = st.sidebar.multiselect(
                    label,
                    options=options,
                    default=[],
                    key=state_key
                )
                if selected:
                    bool_filter = pd.Series(False, index=filtered_df.index)
                    if "Yes" in selected:
                        bool_filter = bool_filter | (filtered_df[col] == True)
                    if "No" in selected:
                        bool_filter = bool_filter | (filtered_df[col] == False)
                    filtered_df = filtered_df[bool_filter]

    st.sidebar.markdown("---")
    st.sidebar.metric("Active Records", f"{len(filtered_df):,}")

    return filtered_df
