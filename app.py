import streamlit as st
import pandas as pd
import src.analysis as analysis
import glob
import os

from src.data_loader import load_and_clean_gtd
from src.filters import get_filtered_dataframe

st.set_page_config(
    page_title="GTD Threat Analysis", 
    page_icon="🛡️", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Application Header
st.title("AI-Based Military Intelligence & Threat Analysis Dashboard")
st.subheader("Historical Terrorism Data Analytics and Machine Learning")
st.markdown("---")

@st.cache_data(show_spinner=False)
def load_data_cached(filepath):
    """Cache the loaded and cleaned dataframe to avoid reloading on every interaction."""
    df, metrics = load_and_clean_gtd(filepath)
    return df, metrics

# Data Loading
df_clean = None
try:
    csv_files = glob.glob("*.csv")
    if not csv_files:
        st.warning("Please place the GTD CSV file in the project directory.")
        st.stop()
        
    filepath = csv_files[0]
    
    with st.spinner("Loading and processing GTD dataset..."):
        df_clean, metrics = load_data_cached(filepath)
        
except Exception as e:
    st.error(f"Failed to load dataset: {e}")
    st.stop()

# --- SIDEBAR NAVIGATION ---
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Go to",
    [
        "Overview",
        "Trend Analysis",
        "Geographic Analysis",
        "Attack & Target Analysis",
        "Casualty Analysis",
        "Weapon Analysis",
        "Machine Learning",
        "Statistical Analysis",
        "Data Explorer",
        "Project Methodology",
        "About"
    ]
)
st.sidebar.markdown("---")

# --- GLOBAL FILTERING ---
filtered_df = get_filtered_dataframe(df_clean)

# --- PAGE ROUTING ---
if page == "Overview":
    st.header("Overview")
    st.write("Welcome to the AI-Based Military Intelligence & Threat Analysis Dashboard.")
    st.info("Navigate using the sidebar to explore different analytical views.")
    
    st.markdown("### Key Performance Indicators (KPIs)")
    
    # Safely get column names
    cols = filtered_df.columns
    
    # Calculate Metrics Safely
    total_incidents = analysis.get_incident_counts(filtered_df)
    
    cas_totals = analysis.get_casualty_totals(filtered_df)
    total_fatalities = int(cas_totals.get('Killed', 0)) if 'Killed' in cols else "N/A"
    total_injuries = int(cas_totals.get('Wounded', 0)) if 'Wounded' in cols else "N/A"
    total_casualties = int(cas_totals.get('Total_Casualties', 0)) if 'total_casualties' in cols else "N/A"
    
    countries_represented = int(filtered_df['Country'].nunique()) if 'Country' in cols else "N/A"
    regions_represented = int(filtered_df['Region'].nunique()) if 'Region' in cols else "N/A"
    
    # These could also go in analysis, but are fast inline unique/sum checks
    successful_incidents = int(filtered_df['successful_incident'].sum()) if 'successful_incident' in cols else "N/A"
    suicide_incidents = int(filtered_df['suicide_incident'].sum()) if 'suicide_incident' in cols else "N/A"

    # Layout using columns (2 rows of 4 columns)
    row1_c1, row1_c2, row1_c3, row1_c4 = st.columns(4)
    row2_c1, row2_c2, row2_c3, row2_c4 = st.columns(4)
    
    with row1_c1:
        st.metric(
            label="Total Incidents", 
            value=f"{total_incidents:,}" if type(total_incidents) == int else total_incidents,
            help="Total number of valid incident records in the currently filtered dataset."
        )
        
    with row1_c2:
        st.metric(
            label="Total Fatalities", 
            value=f"{total_fatalities:,}" if type(total_fatalities) == int else total_fatalities,
            help="Sum of all reported fatalities (nkill). Incidents with unknown fatalities are omitted from this count."
        )
        
    with row1_c3:
        st.metric(
            label="Total Injuries", 
            value=f"{total_injuries:,}" if type(total_injuries) == int else total_injuries,
            help="Sum of all reported non-fatal injuries (nwound). Incidents with unknown injuries are omitted."
        )
        
    with row1_c4:
        st.metric(
            label="Total Casualties", 
            value=f"{total_casualties:,}" if type(total_casualties) == int else total_casualties,
            help="Combined sum of fatalities and injuries where data is available."
        )
        
    with row2_c1:
        st.metric(
            label="Countries Represented", 
            value=f"{countries_represented:,}" if type(countries_represented) == int else countries_represented,
            help="Number of unique countries where these incidents occurred."
        )
        
    with row2_c2:
        st.metric(
            label="Regions Represented", 
            value=f"{regions_represented:,}" if type(regions_represented) == int else regions_represented,
            help="Number of unique geographic regions where these incidents occurred."
        )
        
    with row2_c3:
        st.metric(
            label="Successful Incidents", 
            value=f"{successful_incidents:,}" if type(successful_incidents) == int else successful_incidents,
            help="Total count of incidents classified as 'successful' by the GTD criteria (success=1)."
        )
        
    with row2_c4:
        st.metric(
            label="Suicide Incidents", 
            value=f"{suicide_incidents:,}" if type(suicide_incidents) == int else suicide_incidents,
            help="Total count of incidents classified as suicide attacks (suicide=1)."
        )
    
    st.markdown("---")

elif page == "Trend Analysis":
    st.header("Trend Analysis")
    st.write("Explore temporal patterns of terrorist incidents, fatalities, and injuries over time.")
    
    if len(filtered_df) == 0:
        st.warning("No data available for the selected filters. Please adjust your filter criteria.")
    else:
        import plotly.express as px
        
        # CHART 1 — Annual Incident Trend
        st.subheader("Annual Incident Trend")
        if 'year' in filtered_df.columns:
            yearly_counts = filtered_df['year'].value_counts().reset_index()
            yearly_counts.columns = ['Year', 'Incident Count']
            yearly_counts = yearly_counts.sort_values('Year')
            
            fig1 = px.line(
                yearly_counts, x='Year', y='Incident Count', 
                markers=True, 
                title="Global Incident Frequency by Year",
                labels={'Year': 'Year', 'Incident Count': 'Number of Incidents'}
            )
            fig1.update_layout(hovermode="x unified")
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.error("Year column is missing. Cannot display Annual Incident Trend.")

        # CHART 2, 3, 4 — Annual Fatalities, Injuries, Casualties
        st.subheader("Annual Human Impact")
        col1, col2, col3 = st.columns(3)
        
        if 'year' in filtered_df.columns:
            agg_dict = {}
            if 'Killed' in filtered_df.columns: agg_dict['Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
            if 'Wounded' in filtered_df.columns: agg_dict['Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
            if 'total_casualties' in filtered_df.columns: agg_dict['Casualties'] = pd.NamedAgg(column='total_casualties', aggfunc='sum')
            
            if agg_dict:
                impact_df = filtered_df.groupby('year').agg(**agg_dict).reset_index().sort_values('year')
                
                with col1:
                    if 'Fatalities' in impact_df.columns:
                        fig2 = px.bar(
                            impact_df, x='year', y='Fatalities',
                            title="Annual Fatalities",
                            labels={'year': 'Year', 'Fatalities': 'Total Fatalities'},
                            color_discrete_sequence=['#ef553b']
                        )
                        st.plotly_chart(fig2, use_container_width=True)
                    else:
                        st.warning("Fatality data missing.")
                    
                with col2:
                    if 'Injuries' in impact_df.columns:
                        fig3 = px.bar(
                            impact_df, x='year', y='Injuries',
                            title="Annual Injuries",
                            labels={'year': 'Year', 'Injuries': 'Total Injuries'},
                            color_discrete_sequence=['#fecb52']
                        )
                        st.plotly_chart(fig3, use_container_width=True)
                    else:
                        st.warning("Injury data missing.")
                    
                with col3:
                    if 'Casualties' in impact_df.columns:
                        fig4 = px.bar(
                            impact_df, x='year', y='Casualties',
                            title="Annual Casualties",
                            labels={'year': 'Year', 'Casualties': 'Total Casualties'},
                            color_discrete_sequence=['#ab63fa']
                        )
                        st.plotly_chart(fig4, use_container_width=True)
        
        # CHART 5 & 6 — Monthly Pattern & Decade Comparison
        st.subheader("Temporal Patterns")
        col_m, col_d = st.columns(2)
        
        with col_m:
            if 'Month' in filtered_df.columns:
                # Handle GTD Month == 0 as 'Unknown'
                # In config.py, imonth maps to Month
                month_df = filtered_df.copy()
                
                # Map numeric months to strings, handling 0 or invalid
                month_map = {
                    1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun',
                    7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dec'
                }
                
                def map_month(m):
                    if pd.isna(m): return 'Unknown'
                    try:
                        m_int = int(m)
                        return month_map.get(m_int, 'Unknown')
                    except:
                        return 'Unknown'
                        
                month_df['Month_Label'] = month_df['Month'].apply(map_month)
                
                # We want chronological ordering for the plot, with 'Unknown' at the end
                order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Unknown']
                monthly_counts = month_df['Month_Label'].value_counts().reset_index()
                monthly_counts.columns = ['Month', 'Incident Count']
                
                # Ensure all months are represented in categorical order
                monthly_counts['Month'] = pd.Categorical(monthly_counts['Month'], categories=order, ordered=True)
                monthly_counts = monthly_counts.sort_values('Month')
                
                fig5 = px.bar(
                    monthly_counts, x='Month', y='Incident Count',
                    title="Incidents by Month",
                    labels={'Month': 'Month', 'Incident Count': 'Incidents'}
                )
                st.plotly_chart(fig5, use_container_width=True)
            else:
                st.error("Month data missing.")
                
        with col_d:
            if 'decade' in filtered_df.columns:
                decade_counts = filtered_df['decade'].value_counts().reset_index()
                decade_counts.columns = ['Decade', 'Incident Count']
                decade_counts = decade_counts.sort_values('Decade')
                
                # Convert decade to string for categorical x-axis (e.g. 1970s)
                decade_counts['Decade'] = decade_counts['Decade'].astype(int).astype(str) + "s"
                
                fig6 = px.bar(
                    decade_counts, x='Decade', y='Incident Count',
                    title="Incidents by Decade",
                    labels={'Decade': 'Decade', 'Incident Count': 'Incidents'},
                    color_discrete_sequence=['#00cc96']
                )
                st.plotly_chart(fig6, use_container_width=True)
            else:
                st.error("Decade data missing.")
                
        # Analytical Summary
        st.markdown("---")
        st.markdown("### Analytical Summary")
        
        if 'year' in filtered_df.columns:
            peak_year = yearly_counts.loc[yearly_counts['Incident Count'].idxmax(), 'Year']
            peak_incidents = yearly_counts['Incident Count'].max()
            
            if 'Fatalities' in impact_df.columns and not impact_df['Fatalities'].isna().all():
                peak_fatality_year = impact_df.loc[impact_df['Fatalities'].idxmax(), 'year']
                peak_fatalities = impact_df['Fatalities'].max()
                fatality_text = f"* **Human Impact:** The highest number of fatalities occurred in **{int(peak_fatality_year)}**, with **{peak_fatalities:,.0f}** reported deaths."
            else:
                fatality_text = "* **Human Impact:** Fatality data is unavailable for this subset."
            
            if 'Month' in filtered_df.columns:
                valid_months = monthly_counts[monthly_counts['Month'] != 'Unknown']
                if not valid_months.empty:
                    peak_month = valid_months.loc[valid_months['Incident Count'].idxmax(), 'Month']
                else:
                    peak_month = "N/A"
            else:
                peak_month = "N/A"
                
            summary = f"""
            Based on the currently filtered dataset:
            * **Incident Volume:** Incident counts were highest in **{int(peak_year)}**, recording **{peak_incidents:,}** events.
            {fatality_text}
            * **Seasonality:** Across all represented years, incident frequency was highest during the month of **{peak_month}**.
            
            *Note: Temporal peaks reflect absolute counts within this specific dataset filter and do not imply definitive causation.*
            """
            st.info(summary)

elif page == "Geographic Analysis":
    st.header("Geographic Analysis")
    st.write("Spatial distribution and regional trends of historical incidents.")
    
    if len(filtered_df) == 0:
        st.warning("No data available for the selected filters. Please adjust your filter criteria.")
    else:
        import plotly.express as px
        import numpy as np
        
        st.markdown("---")
        st.subheader("SECTION A & B: Region and Country Analysis")
        colA, colB = st.columns(2)
        
        with colA:
            if 'Region' in filtered_df.columns:
                region_counts = filtered_df['Region'].value_counts().reset_index()
                region_counts.columns = ['Region', 'Incident Count']
                region_counts = region_counts.sort_values('Incident Count', ascending=True) # Ascending for horizontal bar chart
                
                figA = px.bar(
                    region_counts, y='Region', x='Incident Count',
                    orientation='h',
                    title="Incidents by Region",
                    labels={'Incident Count': 'Incidents', 'Region': 'Region'},
                    color_discrete_sequence=['#636EFA']
                )
                st.plotly_chart(figA, use_container_width=True)
            else:
                st.error("Region data missing.")
                
        with colB:
            if 'Country' in filtered_df.columns:
                top_n = st.slider("Select Top N Countries", min_value=5, max_value=25, value=15, step=1)
                country_counts = filtered_df['Country'].value_counts().nlargest(top_n).reset_index()
                country_counts.columns = ['Country', 'Incident Count']
                country_counts = country_counts.sort_values('Incident Count', ascending=True)
                
                figB = px.bar(
                    country_counts, y='Country', x='Incident Count',
                    orientation='h',
                    title=f"Top {top_n} Countries by Incidents",
                    labels={'Incident Count': 'Incidents', 'Country': 'Country'},
                    color_discrete_sequence=['#EF553B']
                )
                st.plotly_chart(figB, use_container_width=True)
            else:
                st.error("Country data missing.")
                
        st.markdown("---")
        st.subheader("SECTION C: Country Casualties & Impact")
        
        if 'Country' in filtered_df.columns:
            impact_metric = st.selectbox(
                "Select Impact Metric for Top 15 Countries:",
                options=["Incidents", "Fatalities", "Injuries", "Total Casualties"]
            )
            
            # Map selection to actual columns
            metric_col_map = {
                "Incidents": None, # Handled by count
                "Fatalities": "Killed" if 'Killed' in filtered_df.columns else None,
                "Injuries": "Wounded" if 'Wounded' in filtered_df.columns else None,
                "Total Casualties": "total_casualties" if 'total_casualties' in filtered_df.columns else None
            }
            target_col = metric_col_map[impact_metric]
            
            if impact_metric == "Incidents":
                impact_df = filtered_df['Country'].value_counts().nlargest(15).reset_index()
                impact_df.columns = ['Country', 'Count']
            else:
                if target_col is None:
                    st.warning(f"{impact_metric} data is not available in the current subset.")
                    impact_df = pd.DataFrame(columns=['Country', 'Count'])
                else:
                    impact_df = filtered_df.groupby('Country')[target_col].sum(skipna=True).nlargest(15).reset_index()
                    impact_df.columns = ['Country', 'Count']
                    
            if not impact_df.empty:
                impact_df = impact_df.sort_values('Count', ascending=True)
                figC = px.bar(
                    impact_df, y='Country', x='Count',
                    orientation='h',
                    title=f"Top 15 Countries by {impact_metric}",
                    labels={'Count': impact_metric, 'Country': 'Country'},
                    color_discrete_sequence=['#00CC96']
                )
                st.plotly_chart(figC, use_container_width=True)
        else:
            st.error("Country data missing for impact analysis.")
            
        st.markdown("---")
        st.subheader("SECTION D: Geographic Map")
        st.info("⚠️ **Usage Disclaimer:** This map aggregates historical incidents strictly for academic analysis. It does not provide operational targeting functionality or individual-level tactical recommendations.")
        
        has_coords = 'Latitude' in filtered_df.columns and 'Longitude' in filtered_df.columns
        valid_coords_df = filtered_df.dropna(subset=['Latitude', 'Longitude']) if has_coords else pd.DataFrame()
        
        if len(valid_coords_df) > 0:
            agg_level = st.radio("Aggregate Map By:", options=["Coordinate (Raw/Density)", "Country", "Region", "Year"], horizontal=True)
            
            if agg_level == "Coordinate (Raw/Density)":
                agg_geo = analysis.get_geographic_aggregation(valid_coords_df, round_decimals=1)
                
                figD = px.scatter_geo(
                    agg_geo,
                    lat='Latitude',
                    lon='Longitude',
                    size='Incident Count',
                    title="Historical Incident Density",
                    opacity=0.5,
                    color_discrete_sequence=['red']
                )
                figD.update_geos(projection_type="natural earth", showcountries=True)
                st.plotly_chart(figD, use_container_width=True)
                
            elif agg_level == "Country":
                if 'Country' in valid_coords_df.columns:
                    country_agg = valid_coords_df.groupby('Country').agg(
                        Count=('Latitude', 'count'),
                        lat=('Latitude', 'mean'),
                        lon=('Longitude', 'mean')
                    ).reset_index()
                    figD = px.scatter_geo(
                        country_agg, lat='lat', lon='lon', size='Count',
                        hover_name='Country', title="Country-level Incident Aggregation",
                        color_discrete_sequence=['orange']
                    )
                    figD.update_geos(projection_type="natural earth", showcountries=True)
                    st.plotly_chart(figD, use_container_width=True)
                else:
                    st.warning("Country data missing for aggregation.")
                    
            elif agg_level == "Region":
                if 'Region' in valid_coords_df.columns:
                    region_agg = valid_coords_df.groupby('Region').agg(
                        Count=('Latitude', 'count'),
                        lat=('Latitude', 'mean'),
                        lon=('Longitude', 'mean')
                    ).reset_index()
                    figD = px.scatter_geo(
                        region_agg, lat='lat', lon='lon', size='Count',
                        hover_name='Region', title="Region-level Incident Aggregation",
                        color_discrete_sequence=['purple']
                    )
                    figD.update_geos(projection_type="natural earth", showcountries=True)
                    st.plotly_chart(figD, use_container_width=True)
                else:
                    st.warning("Region data missing for aggregation.")
                    
            elif agg_level == "Year":
                if 'year' in valid_coords_df.columns:
                    figD = px.scatter_geo(
                        valid_coords_df, lat='Latitude', lon='Longitude',
                        color='year', title="Historical Incidents by Year",
                        opacity=0.5
                    )
                    figD.update_geos(projection_type="natural earth", showcountries=True)
                    st.plotly_chart(figD, use_container_width=True)
                else:
                    st.warning("Year data missing for aggregation.")
        else:
            st.warning("Valid geographic coordinates are insufficient or missing in this subset. Falling back to Region/Country summary.")
            # Fallback is effectively handled by Sections A and B above.
            
        st.markdown("---")
        st.subheader("SECTION E: Regional Trend")
        
        if 'Region' in filtered_df.columns and 'year' in filtered_df.columns:
            unique_regions = sorted([str(r) for r in filtered_df['Region'].dropna().unique()])
            selected_regions = st.multiselect(
                "Select up to 5 Regions to compare trends:",
                options=unique_regions,
                default=unique_regions[:min(3, len(unique_regions))],
                max_selections=5
            )
            
            if selected_regions:
                trend_df = filtered_df[filtered_df['Region'].isin(selected_regions)]
                region_trend = trend_df.groupby(['year', 'Region']).size().reset_index(name='Incident Count')
                
                figE = px.line(
                    region_trend, x='year', y='Incident Count', color='Region',
                    markers=True, title="Regional Incident Trends over Time",
                    labels={'year': 'Year'}
                )
                figE.update_layout(hovermode="x unified")
                st.plotly_chart(figE, use_container_width=True)
            else:
                st.info("Please select at least one region to view the trend.")
        else:
            st.error("Region or Year data missing for Regional Trend analysis.")

elif page == "Attack & Target Analysis":
    st.header("Attack & Target Analysis")
    st.write("Historical descriptive statistics regarding primary modes of attack and chosen targets.")
    st.info("⚠️ **Note:** These visualizations reflect historical descriptive statistics based on the GTD coding system and do not constitute operational recommendations.")
    
    if len(filtered_df) == 0:
        st.warning("No data available for the selected filters.")
    elif 'AttackType' not in filtered_df.columns:
        st.error("Attack Type data is missing from this dataset.")
    else:
        import plotly.express as px
        
        # 1. Attack Type Distribution
        st.subheader("1. Attack Type Distribution")
        attack_dist = filtered_df['AttackType'].value_counts().reset_index()
        attack_dist.columns = ['Attack Type', 'Incident Count']
        attack_dist = attack_dist.sort_values('Incident Count', ascending=True) # Ascending for horizontal bar
        
        fig1 = px.bar(
            attack_dist, y='Attack Type', x='Incident Count', orientation='h',
            title="Frequency of Primary Attack Types",
            labels={'Incident Count': 'Incidents', 'Attack Type': 'Attack Type'},
            color_discrete_sequence=['#1f77b4']
        )
        st.plotly_chart(fig1, use_container_width=True)
        
        # 2. Attack Type Trend
        st.subheader("2. Attack Type Trend")
        if 'year' in filtered_df.columns:
            unique_attacks = sorted([str(x) for x in filtered_df['AttackType'].dropna().unique()])
            default_selections = unique_attacks[:min(3, len(unique_attacks))]
            
            selected_attacks = st.multiselect(
                "Select up to 5 Attack Types to track over time:",
                options=unique_attacks,
                default=default_selections,
                max_selections=5
            )
            
            if selected_attacks:
                trend_df = filtered_df[filtered_df['AttackType'].isin(selected_attacks)]
                attack_trend = trend_df.groupby(['year', 'AttackType']).size().reset_index(name='Incident Count')
                
                fig2 = px.line(
                    attack_trend, x='year', y='Incident Count', color='AttackType',
                    markers=True, title="Incident Volume by Attack Type over Time",
                    labels={'year': 'Year', 'AttackType': 'Attack Type'}
                )
                fig2.update_layout(hovermode="x unified")
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("Please select at least one Attack Type.")
        else:
            st.warning("Year data missing. Cannot plot temporal trends.")
            
        # 3. Attack Type Casualty Analysis
        st.subheader("3. Human Impact by Attack Type")
        
        impact_cols = {}
        if 'Killed' in filtered_df.columns: impact_cols['Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
        if 'Wounded' in filtered_df.columns: impact_cols['Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
        if 'total_casualties' in filtered_df.columns: impact_cols['Total Casualties'] = pd.NamedAgg(column='total_casualties', aggfunc='sum')
        
        if impact_cols:
            casualty_df = filtered_df.groupby('AttackType').agg(**impact_cols).reset_index()
            
            c1, c2, c3 = st.columns(3)
            with c1:
                if 'Fatalities' in casualty_df.columns:
                    fatalities_df = casualty_df.sort_values('Fatalities', ascending=True)
                    fig3a = px.bar(
                        fatalities_df, y='AttackType', x='Fatalities', orientation='h',
                        title="Fatalities", labels={'AttackType': ''}, color_discrete_sequence=['#ef553b']
                    )
                    st.plotly_chart(fig3a, use_container_width=True)
            with c2:
                if 'Injuries' in casualty_df.columns:
                    injuries_df = casualty_df.sort_values('Injuries', ascending=True)
                    fig3b = px.bar(
                        injuries_df, y='AttackType', x='Injuries', orientation='h',
                        title="Injuries", labels={'AttackType': ''}, color_discrete_sequence=['#fecb52']
                    )
                    st.plotly_chart(fig3b, use_container_width=True)
            with c3:
                if 'Total Casualties' in casualty_df.columns:
                    tot_cas_df = casualty_df.sort_values('Total Casualties', ascending=True)
                    fig3c = px.bar(
                        tot_cas_df, y='AttackType', x='Total Casualties', orientation='h',
                        title="Total Casualties", labels={'AttackType': ''}, color_discrete_sequence=['#ab63fa']
                    )
                    st.plotly_chart(fig3c, use_container_width=True)
        else:
            st.warning("Casualty metrics (Fatalities, Injuries) are unavailable in this dataset.")
            
        # 4. Attack Success Rate
        st.subheader("4. Attack Success Rate")
        if 'successful_incident' in filtered_df.columns:
            # Calculate success percentage: sum(success) / count(success) * 100
            success_df = filtered_df.groupby('AttackType').agg(
                Total=('successful_incident', 'count'),
                Successful=('successful_incident', 'sum')
            ).reset_index()
            
            # Filter out attack types with very few incidents to avoid skewed percentages (optional, but good practice)
            # We'll just calculate the rate for all for now, as requested.
            success_df['Success Rate (%)'] = (success_df['Successful'] / success_df['Total']) * 100
            success_df = success_df.sort_values('Success Rate (%)', ascending=True)
            
            fig4 = px.bar(
                success_df, y='AttackType', x='Success Rate (%)', orientation='h',
                title="Percentage of Successful Incidents by Attack Type",
                hover_data={'Total': True, 'Successful': True},
                labels={'AttackType': 'Attack Type'},
                color_discrete_sequence=['#00cc96']
            )
            # Set x-axis limit from 0 to 100%
            fig4.update_layout(xaxis=dict(range=[0, 100]))
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.warning("Success/Failure data is missing.")
            
        # 5. Attack Type x Region Heatmap
        st.subheader("5. Regional Distribution of Attack Types")
        if 'Region' in filtered_df.columns:
            heatmap_df = filtered_df.groupby(['Region', 'AttackType']).size().reset_index(name='Incident Count')
            
            # Pivot for the heatmap
            pivot_df = heatmap_df.pivot(index='Region', columns='AttackType', values='Incident Count').fillna(0)
            
            fig5 = px.imshow(
                pivot_df,
                labels=dict(x="Primary Attack Type", y="Region", color="Incident Count"),
                x=pivot_df.columns,
                y=pivot_df.index,
                aspect="auto",
                title="Heatmap: Attack Type vs Region",
                color_continuous_scale="Viridis"
            )
            fig5.update_xaxes(tickangle=45)
            st.plotly_chart(fig5, use_container_width=True)
        else:
            st.warning("Region data is missing.")
            
        st.markdown("---")
        st.header("Target Analysis")
        
        if 'TargetType' not in filtered_df.columns:
            st.warning("Target Type data is missing from this dataset.")
        else:
            # 1. Target Type Distribution
            st.subheader("1. Target Type Distribution")
            target_dist = analysis.get_target_statistics(filtered_df)
            target_dist = target_dist.rename(columns={'TargetType': 'Target Type'})
            target_dist = target_dist.sort_values('Incident Count', ascending=True)
            
            fig_t1 = px.bar(
                target_dist, y='Target Type', x='Incident Count', orientation='h',
                title="Frequency of Primary Target Types",
                labels={'Incident Count': 'Incidents', 'Target Type': 'Target Type'},
                color_discrete_sequence=['#ff7f0e']
            )
            st.plotly_chart(fig_t1, use_container_width=True)
            
            # 2. Target Type Trend
            st.subheader("2. Target Type Trend")
            if 'year' in filtered_df.columns:
                unique_targets = sorted([str(x) for x in filtered_df['TargetType'].dropna().unique()])
                default_target_selections = unique_targets[:min(3, len(unique_targets))]
                
                selected_targets = st.multiselect(
                    "Select up to 5 Target Types to track over time:",
                    options=unique_targets,
                    default=default_target_selections,
                    max_selections=5
                )
                
                if selected_targets:
                    trend_t_df = filtered_df[filtered_df['TargetType'].isin(selected_targets)]
                    target_trend = trend_t_df.groupby(['year', 'TargetType']).size().reset_index(name='Incident Count')
                    
                    fig_t2 = px.line(
                        target_trend, x='year', y='Incident Count', color='TargetType',
                        markers=True, title="Incident Volume by Target Type over Time",
                        labels={'year': 'Year', 'TargetType': 'Target Type'}
                    )
                    fig_t2.update_layout(hovermode="x unified")
                    st.plotly_chart(fig_t2, use_container_width=True)
                else:
                    st.info("Please select at least one Target Type.")
            else:
                st.warning("Year data missing. Cannot plot temporal trends.")
                
            # 3. Target Type Casualty Analysis
            st.subheader("3. Human Impact by Target Type")
            if impact_cols: # Reusing impact_cols from attack analysis
                cas_target_df = filtered_df.groupby('TargetType').agg(**impact_cols).reset_index()
                
                tc1, tc2, tc3 = st.columns(3)
                with tc1:
                    if 'Fatalities' in cas_target_df.columns:
                        f_df = cas_target_df.sort_values('Fatalities', ascending=True)
                        fig_t3a = px.bar(f_df, y='TargetType', x='Fatalities', orientation='h', title="Fatalities", color_discrete_sequence=['#ef553b'])
                        st.plotly_chart(fig_t3a, use_container_width=True)
                with tc2:
                    if 'Injuries' in cas_target_df.columns:
                        i_df = cas_target_df.sort_values('Injuries', ascending=True)
                        fig_t3b = px.bar(i_df, y='TargetType', x='Injuries', orientation='h', title="Injuries", color_discrete_sequence=['#fecb52'])
                        st.plotly_chart(fig_t3b, use_container_width=True)
                with tc3:
                    if 'Total Casualties' in cas_target_df.columns:
                        t_df = cas_target_df.sort_values('Total Casualties', ascending=True)
                        fig_t3c = px.bar(t_df, y='TargetType', x='Total Casualties', orientation='h', title="Total Casualties", color_discrete_sequence=['#ab63fa'])
                        st.plotly_chart(fig_t3c, use_container_width=True)
            else:
                st.warning("Casualty metrics unavailable.")
                
            # 4. Region x Target Type
            st.subheader("4. Regional Distribution of Targets")
            if 'Region' in filtered_df.columns:
                heat_target_df = filtered_df.groupby(['Region', 'TargetType']).size().reset_index(name='Incident Count')
                pivot_target_df = heat_target_df.pivot(index='Region', columns='TargetType', values='Incident Count').fillna(0)
                
                fig_t4 = px.imshow(
                    pivot_target_df,
                    labels=dict(x="Primary Target Type", y="Region", color="Incident Count"),
                    x=pivot_target_df.columns, y=pivot_target_df.index, aspect="auto",
                    title="Heatmap: Target Type vs Region", color_continuous_scale="Plasma"
                )
                fig_t4.update_xaxes(tickangle=45)
                st.plotly_chart(fig_t4, use_container_width=True)
            else:
                st.warning("Region data missing.")
                
        # 5. Target Nationality Analysis
        st.subheader("5. Target Nationality Analysis")
        if 'Target_Nationality' in filtered_df.columns:
            nat_n = st.slider("Select Top N Nationalities", min_value=5, max_value=25, value=10, step=1)
            nat_dist = filtered_df['Target_Nationality'].value_counts().nlargest(nat_n).reset_index()
            nat_dist.columns = ['Target Nationality', 'Incident Count']
            nat_dist = nat_dist.sort_values('Incident Count', ascending=True)
            
            fig_t5 = px.bar(
                nat_dist, y='Target Nationality', x='Incident Count', orientation='h',
                title=f"Top {nat_n} Target Nationalities",
                labels={'Incident Count': 'Incidents'}, color_discrete_sequence=['#2ca02c']
            )
            st.plotly_chart(fig_t5, use_container_width=True)
        else:
            st.warning("Target Nationality data is missing from the dataset.")

elif page == "Casualty Analysis":
    st.header("Casualty Analysis")
    st.write("In-depth analysis of fatalities, injuries, and perpetrator casualties.")
    
    if len(filtered_df) == 0:
        st.warning("No data available for the selected filters.")
    else:
        import plotly.express as px
        
        # 1 & 2: Histograms
        st.subheader("1 & 2. Distribution of Casualties")
        st.info("💡 **Visualization Note:** Casualty data is often highly skewed, with many zero-casualty incidents and a few extreme outliers. A logarithmic scale helps reveal underlying distribution patterns without altering the raw data.")
        use_log = st.checkbox("Use Logarithmic Scale for Histograms", value=True)
        
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            if 'Killed' in filtered_df.columns:
                fig_c1 = px.histogram(
                    filtered_df, x='Killed', nbins=50,
                    title="Fatalities Distribution",
                    labels={'Killed': 'Number of Fatalities'},
                    log_y=use_log, color_discrete_sequence=['#ef553b']
                )
                st.plotly_chart(fig_c1, use_container_width=True)
            else:
                st.warning("Fatalities data missing.")
                
        with col_c2:
            if 'Wounded' in filtered_df.columns:
                fig_c2 = px.histogram(
                    filtered_df, x='Wounded', nbins=50,
                    title="Injuries Distribution",
                    labels={'Wounded': 'Number of Injuries'},
                    log_y=use_log, color_discrete_sequence=['#fecb52']
                )
                st.plotly_chart(fig_c2, use_container_width=True)
            else:
                st.warning("Injuries data missing.")
                
        # 3. Scatter Plot (Fatalities vs Injuries)
        st.subheader("3. Fatalities vs Injuries")
        if 'Killed' in filtered_df.columns and 'Wounded' in filtered_df.columns:
            cas_scatter = analysis.get_casualty_scatter_aggregation(filtered_df)
            if not cas_scatter.empty:
                fig_c3 = px.scatter(
                    cas_scatter, x='Injuries', y='Fatalities', size='Incident Count',
                    opacity=0.6, render_mode='webgl',
                    title="Incident-Level Observation: Fatalities vs Injuries (Aggregated)",
                    labels={'Injuries': 'Total Injuries', 'Fatalities': 'Total Fatalities'},
                    color_discrete_sequence=['#ab63fa']
                )
            else:
                fig_c3 = px.scatter(title="Incident-Level Observation: Fatalities vs Injuries")
            st.plotly_chart(fig_c3, use_container_width=True)
            
        # 4 & 5. Annual Trends (including Perpetrators)
        st.subheader("4 & 5. Annual Casualty Trends")
        if 'year' in filtered_df.columns:
            agg_cols = {}
            if 'Killed' in filtered_df.columns: agg_cols['Total Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
            if 'Terrorists_Killed' in filtered_df.columns: agg_cols['Perpetrator Fatalities'] = pd.NamedAgg(column='Terrorists_Killed', aggfunc='sum')
            if 'Wounded' in filtered_df.columns: agg_cols['Total Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
            
            if agg_cols:
                trend_c_df = filtered_df.groupby('year').agg(**agg_cols).reset_index()
                # Melt the dataframe for a multi-line plotly chart
                melted_trend = trend_c_df.melt(id_vars='year', var_name='Metric', value_name='Count')
                
                fig_c4 = px.line(
                    melted_trend, x='year', y='Count', color='Metric', markers=True,
                    title="Annual Casualties (Civilian & Perpetrator)",
                    labels={'year': 'Year', 'Count': 'Total People'}
                )
                fig_c4.update_layout(hovermode="x unified")
                st.plotly_chart(fig_c4, use_container_width=True)
            else:
                st.warning("Casualty data missing for trends.")
                
        # 6. Attack Type vs Average Casualties
        st.subheader("6. Average Casualties by Attack Type")
        if 'AttackType' in filtered_df.columns and 'total_casualties' in filtered_df.columns:
            avg_cas = analysis.get_casualty_statistics(filtered_df, 'AttackType').rename(columns={'AttackType': 'Attack Type'})
            if 'Average Total Casualties' in avg_cas.columns:
                avg_cas = avg_cas.rename(columns={'Average Total Casualties': 'Average Casualties'}).sort_values('Average Casualties', ascending=True)
            else:
                avg_cas = pd.DataFrame(columns=['Attack Type', 'Average Casualties'])
            
            fig_c5 = px.bar(
                avg_cas, y='Attack Type', x='Average Casualties', orientation='h',
                title="Average Casualties per Incident",
                color_discrete_sequence=['#00cc96']
            )
            st.plotly_chart(fig_c5, use_container_width=True)
            
        # 7. Region vs Total Casualties
        st.subheader("7. Regional Casualty Burden")
        if 'Region' in filtered_df.columns and 'total_casualties' in filtered_df.columns:
            reg_cas = analysis.get_region_statistics(filtered_df)
            if 'Total Casualties' in reg_cas.columns:
                reg_cas = reg_cas[['Region', 'Total Casualties']].sort_values('Total Casualties', ascending=True)
            else:
                reg_cas = pd.DataFrame(columns=['Region', 'Total Casualties'])
            
            fig_c6 = px.bar(
                reg_cas, y='Region', x='Total Casualties', orientation='h',
                title="Total Casualties by Region",
                color_discrete_sequence=['#17becf']
            )
            st.plotly_chart(fig_c6, use_container_width=True)
            
        # 8. Success vs Casualties
        st.subheader("8. Impact of Attack Success")
        if 'successful_incident' in filtered_df.columns and 'total_casualties' in filtered_df.columns:
            succ_cas = filtered_df.groupby('successful_incident').agg(
                Avg_Casualties=('total_casualties', 'mean'),
                Total_Casualties=('total_casualties', 'sum')
            ).reset_index()
            
            succ_cas['Status'] = succ_cas['successful_incident'].apply(lambda x: 'Successful' if x else 'Failed')
            
            col_s1, col_s2 = st.columns(2)
            with col_s1:
                fig_s1 = px.bar(
                    succ_cas, x='Status', y='Total_Casualties', color='Status',
                    title="Total Casualties (Sum)",
                    labels={'Total_Casualties': 'Total Casualties'},
                    color_discrete_map={'Successful': '#d62728', 'Failed': '#7f7f7f'}
                )
                st.plotly_chart(fig_s1, use_container_width=True)
            with col_s2:
                fig_s2 = px.bar(
                    succ_cas, x='Status', y='Avg_Casualties', color='Status',
                    title="Average Casualties (Mean)",
                    labels={'Avg_Casualties': 'Average Casualties per Incident'},
                    color_discrete_map={'Successful': '#d62728', 'Failed': '#7f7f7f'}
                )
                st.plotly_chart(fig_s2, use_container_width=True)
                
elif page == "Weapon Analysis":
    st.header("Historical Weapon-Category Analysis")
    st.write("Historical incident distribution by recorded weapon category.")
    st.info("⚠️ **Note:** These charts provide strictly descriptive historical statistics of recorded incidents. They do not predict future events, compare weapons for effectiveness, or generate tactical recommendations.")
    
    if len(filtered_df) == 0:
        st.warning("No data available for the selected filters.")
    elif 'WeaponType' not in filtered_df.columns:
        st.error("Weapon Type data is missing from the dataset.")
    else:
        import plotly.express as px
        
        # 1. Weapon Category Frequency
        st.subheader("1. Weapon Category Frequency")
        weap_dist = analysis.get_weapon_statistics(filtered_df)
        weap_dist = weap_dist.rename(columns={'WeaponType': 'Weapon Category'})
        weap_dist = weap_dist.sort_values('Incident Count', ascending=True)
        
        fig_w1 = px.bar(
            weap_dist, y='Weapon Category', x='Incident Count', orientation='h',
            title="Historical Frequency by Weapon Category",
            labels={'Incident Count': 'Recorded Incidents'},
            color_discrete_sequence=['#8c564b']
        )
        st.plotly_chart(fig_w1, use_container_width=True)
        
        # Optional: Subtype frequency if available
        if 'WeaponSubType' in filtered_df.columns:
            st.markdown("**Top 10 Weapon Sub-Categories (where available)**")
            weap_sub = filtered_df['WeaponSubType'].value_counts().nlargest(10).reset_index()
            weap_sub.columns = ['Weapon Sub-Category', 'Incident Count']
            weap_sub = weap_sub.sort_values('Incident Count', ascending=True)
            
            fig_w1b = px.bar(
                weap_sub, y='Weapon Sub-Category', x='Incident Count', orientation='h',
                color_discrete_sequence=['#c49c94'], height=300
            )
            st.plotly_chart(fig_w1b, use_container_width=True)
            
        # 2. Weapon category trend over time
        st.subheader("2. Weapon Category Trend Over Time")
        if 'year' in filtered_df.columns:
            unique_weaps = sorted([str(x) for x in filtered_df['WeaponType'].dropna().unique()])
            default_weaps = unique_weaps[:min(3, len(unique_weaps))]
            
            selected_weaps = st.multiselect(
                "Select up to 5 Weapon Categories to track historically:",
                options=unique_weaps,
                default=default_weaps,
                max_selections=5
            )
            
            if selected_weaps:
                trend_w_df = filtered_df[filtered_df['WeaponType'].isin(selected_weaps)]
                weap_trend = trend_w_df.groupby(['year', 'WeaponType']).size().reset_index(name='Incident Count')
                
                fig_w2 = px.line(
                    weap_trend, x='year', y='Incident Count', color='WeaponType',
                    markers=True, title="Historical Volume by Weapon Category",
                    labels={'year': 'Year', 'WeaponType': 'Weapon Category'}
                )
                fig_w2.update_layout(hovermode="x unified")
                st.plotly_chart(fig_w2, use_container_width=True)
            else:
                st.info("Please select at least one Weapon Category.")
        else:
            st.warning("Year data missing.")
            
        # 3. Weapon category vs incident count by region
        st.subheader("3. Weapon Category by Region")
        if 'Region' in filtered_df.columns:
            weap_reg_df = filtered_df.groupby(['Region', 'WeaponType']).size().reset_index(name='Incident Count')
            pivot_weap_reg = weap_reg_df.pivot(index='Region', columns='WeaponType', values='Incident Count').fillna(0)
            
            fig_w3 = px.imshow(
                pivot_weap_reg,
                labels=dict(x="Weapon Category", y="Region", color="Incident Count"),
                x=pivot_weap_reg.columns, y=pivot_weap_reg.index, aspect="auto",
                title="Historical Incident Count: Weapon Category vs Region",
                color_continuous_scale="Cividis"
            )
            fig_w3.update_xaxes(tickangle=45)
            st.plotly_chart(fig_w3, use_container_width=True)
        else:
            st.warning("Region data missing.")
            
        # 4. Weapon category vs historical casualty statistics
        st.subheader("4. Historical Casualties by Weapon Category")
        cas_w_cols = {}
        if 'Killed' in filtered_df.columns: cas_w_cols['Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
        if 'Wounded' in filtered_df.columns: cas_w_cols['Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
        
        if cas_w_cols:
            cas_weap_df = filtered_df.groupby('WeaponType').agg(**cas_w_cols).reset_index()
            
            w_c1, w_c2 = st.columns(2)
            with w_c1:
                if 'Fatalities' in cas_weap_df.columns:
                    f_w_df = cas_weap_df.sort_values('Fatalities', ascending=True)
                    fig_w4a = px.bar(
                        f_w_df, y='WeaponType', x='Fatalities', orientation='h',
                        title="Historical Fatalities", color_discrete_sequence=['#d62728'],
                        labels={'WeaponType': ''}
                    )
                    st.plotly_chart(fig_w4a, use_container_width=True)
            with w_c2:
                if 'Injuries' in cas_weap_df.columns:
                    i_w_df = cas_weap_df.sort_values('Injuries', ascending=True)
                    fig_w4b = px.bar(
                        i_w_df, y='WeaponType', x='Injuries', orientation='h',
                        title="Historical Injuries", color_discrete_sequence=['#ff9896'],
                        labels={'WeaponType': ''}
                    )
                    st.plotly_chart(fig_w4b, use_container_width=True)
        else:
            st.warning("Casualty metrics missing.")
elif page == "Machine Learning":
    st.header("Machine Learning Analysis")
    st.info("⚠️ **Note:** The GTD is primarily an incident-level historical dataset rather than a dataset containing a validated future-threat target variable. Therefore, unsupervised clustering is used as the primary ML method.")
    
    if len(filtered_df) == 0:
        st.warning("No data available for the selected filters.")
    else:
        from sklearn.cluster import KMeans
        from sklearn.preprocessing import StandardScaler, OneHotEncoder
        from sklearn.impute import SimpleImputer
        from sklearn.compose import ColumnTransformer
        from sklearn.pipeline import Pipeline
        from sklearn.decomposition import PCA
        from sklearn.metrics import silhouette_score
        import plotly.express as px
        
        # Candidate Features based on existing columns
        candidate_num = ['Killed', 'Wounded', 'Success', 'Suicide', 'Multiple_Attack', 'Property_Damage']
        candidate_cat = ['Region', 'AttackType', 'TargetType']
        
        num_features = [c for c in candidate_num if c in filtered_df.columns]
        cat_features = [c for c in candidate_cat if c in filtered_df.columns]
        all_features = num_features + cat_features
        
        if not all_features:
            st.error("Insufficient features available for clustering.")
        else:
            st.subheader("Unsupervised Learning: K-Means Clustering")
            
            # Subsampling for performance (Silhouette score is O(N^2) and PCA/KMeans scale better but still heavy on Streamlit)
            SAMPLE_SIZE = min(10000, len(filtered_df))
            ml_df = filtered_df.sample(n=SAMPLE_SIZE, random_state=42).copy()
            if len(filtered_df) > SAMPLE_SIZE:
                st.caption(f"*Performance Note: Dataset randomly sampled to {SAMPLE_SIZE:,} records for responsive machine learning analysis.*")
                
            k = st.slider("Select Number of Clusters (K):", min_value=2, max_value=6, value=3)
            
            # Build Preprocessing Pipeline
            num_transformer = Pipeline(steps=[
                ('imputer', SimpleImputer(strategy='median')),
                ('scaler', StandardScaler())
            ])
            cat_transformer = Pipeline(steps=[
                ('imputer', SimpleImputer(strategy='constant', fill_value='Unknown')),
                ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
            ])
            preprocessor = ColumnTransformer(
                transformers=[
                    ('num', num_transformer, num_features),
                    ('cat', cat_transformer, cat_features)
                ]
            )
            
            with st.spinner("Processing data and fitting models..."):
                # Fit and Transform Features
                X_processed = preprocessor.fit_transform(ml_df[all_features])
                
                # Calculate Inertia for Elbow Curve
                inertias = []
                K_range = range(2, 7)
                for i in K_range:
                    km = KMeans(n_clusters=i, random_state=42, n_init=10)
                    km.fit(X_processed)
                    inertias.append(km.inertia_)
                
                # Selected K Model
                kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
                clusters = kmeans.fit_predict(X_processed)
                
                # Silhouette Score
                sil_score = silhouette_score(X_processed, clusters, random_state=42)
                
                # PCA for 2D Visualization
                pca = PCA(n_components=2, random_state=42)
                X_pca = pca.fit_transform(X_processed)
                
                # Map back to original dataframe for viz
                ml_df['Cluster'] = [f"Historical Incident Cluster {c+1}" for c in clusters]
                ml_df['PCA1'] = X_pca[:, 0]
                ml_df['PCA2'] = X_pca[:, 1]
                
            # --- MODEL EXPLANATION ---
            st.markdown("### Model Explanation")
            col_m1, col_m2 = st.columns(2)
            with col_m1:
                st.markdown("**Preprocessing Pipeline:**")
                st.markdown("- **Numeric Pipeline:** SimpleImputer (Median) ➔ StandardScaler")
                st.markdown("- **Categorical Pipeline:** SimpleImputer (Constant) ➔ OneHotEncoder")
                st.markdown(f"**Selected Numeric Features:** {', '.join(num_features)}")
                st.markdown(f"**Selected Categorical Features:** {', '.join(cat_features)}")
            with col_m2:
                st.markdown("**Model Metrics:**")
                st.metric("Records Used", f"{SAMPLE_SIZE:,}")
                st.metric("Clusters (K)", k)
                st.metric("Silhouette Score", f"{sil_score:.3f}")
                
            st.markdown("---")
            
            # --- VISUALIZATIONS ---
            c_left, c_right = st.columns(2)
            with c_left:
                st.markdown("### Elbow Method (Inertia)")
                fig_elbow = px.line(
                    x=list(K_range), y=inertias, markers=True, 
                    labels={'x': 'Number of Clusters (K)', 'y': 'Inertia'}
                )
                fig_elbow.add_vline(x=k, line_dash="dash", line_color="red", annotation_text=f" Selected K={k}")
                st.plotly_chart(fig_elbow, use_container_width=True)
                
            with c_right:
                st.markdown("### Cluster Sizes")
                cluster_counts = ml_df['Cluster'].value_counts().reset_index()
                cluster_counts.columns = ['Cluster', 'Incident Count']
                fig_sizes = px.bar(
                    cluster_counts, x='Cluster', y='Incident Count',
                    color='Cluster'
                )
                st.plotly_chart(fig_sizes, use_container_width=True)
                
            st.markdown("### PCA 2D Visualization")
            fig_pca = px.scatter(
                ml_df, x='PCA1', y='PCA2', color='Cluster', opacity=0.5,
                hover_data=num_features,
                title="2D PCA Projection of Incident Clusters"
            )
            st.plotly_chart(fig_pca, use_container_width=True)
            
            st.markdown("### Cluster Feature Summaries")
            st.write("Average values of numeric features within each statistical cluster:")
            cluster_summary = ml_df.groupby('Cluster')[num_features].mean().round(2)
            st.dataframe(cluster_summary, use_container_width=True)

elif page == "Statistical Analysis":
    st.header("Advanced Statistical Analysis")
    st.write("Exploratory data analysis, descriptive statistics, and observed relationships.")
    st.info("⚠️ **Note:** Correlations and statistical differences indicate observed relationships and historical patterns. They do not imply that one variable *causes* or *leads to* changes in another.")
    
    if len(filtered_df) == 0:
        st.warning("No data available.")
    else:
        import plotly.express as px
        import scipy.stats as stats
        
        # 1 & 2 & 3. Summary & Distribution Statistics
        stat_vars = ['Killed', 'Wounded', 'total_casualties', 'Success', 'Suicide', 'Property_Damage']
        avail_vars = [v for v in stat_vars if v in filtered_df.columns]
        
        if avail_vars:
            st.subheader("1, 2 & 3. Summary & Distribution Statistics")
            st.write("Mean, median, standard deviation, minimum, maximum, and quartiles for historical numerical variables.")
            
            # Use pandas describe for distributions
            desc_df = filtered_df[avail_vars].describe().T
            st.dataframe(desc_df, use_container_width=True)
            
            st.subheader("Correlation Matrix")
            # Calculate correlation (Spearman rank for skewed data)
            corr_matrix = analysis.get_correlation_matrix(filtered_df, method='spearman')
            fig_corr = px.imshow(
                corr_matrix, 
                text_auto=".2f", 
                aspect="auto",
                color_continuous_scale="RdBu_r",
                title="Spearman Rank Correlation (Robust to outliers)"
            )
            st.plotly_chart(fig_corr, use_container_width=True)
            
        # 4 & 5. Comparative Analysis
        st.markdown("---")
        st.subheader("4 & 5. Comparative Historical Analysis")
        st.write("Compare historical casualty statistics across distinct groupings.")
        
        grp_opts = []
        if 'Region' in filtered_df.columns: grp_opts.append('Region')
        if 'AttackType' in filtered_df.columns: grp_opts.append('AttackType')
        if 'TargetType' in filtered_df.columns: grp_opts.append('TargetType')
        
        if grp_opts:
            col_g1, col_g2 = st.columns(2)
            with col_g1:
                group_col = st.selectbox("Group By:", options=grp_opts)
            with col_g2:
                metric_opts = [
                    "Incident Count", 
                    "Average Fatalities", "Median Fatalities",
                    "Average Injuries", "Median Injuries",
                    "Average Total Casualties"
                ]
                metric_sel = st.selectbox("Metric:", options=metric_opts)
            
            # Map selection to agg logic
            if metric_sel == "Incident Count":
                comp_df = filtered_df.groupby(group_col).size().reset_index(name='Value')
            elif metric_sel == "Average Fatalities" and 'Killed' in avail_vars:
                comp_df = filtered_df.groupby(group_col)['Killed'].mean().reset_index(name='Value')
            elif metric_sel == "Median Fatalities" and 'Killed' in avail_vars:
                comp_df = filtered_df.groupby(group_col)['Killed'].median().reset_index(name='Value')
            elif metric_sel == "Average Injuries" and 'Wounded' in avail_vars:
                comp_df = filtered_df.groupby(group_col)['Wounded'].mean().reset_index(name='Value')
            elif metric_sel == "Median Injuries" and 'Wounded' in avail_vars:
                comp_df = filtered_df.groupby(group_col)['Wounded'].median().reset_index(name='Value')
            elif metric_sel == "Average Total Casualties" and 'total_casualties' in avail_vars:
                comp_df = filtered_df.groupby(group_col)['total_casualties'].mean().reset_index(name='Value')
            else:
                st.warning(f"Data required for '{metric_sel}' is unavailable.")
                comp_df = pd.DataFrame()
                
            if not comp_df.empty:
                comp_df = comp_df.sort_values('Value', ascending=True)
                fig_comp = px.bar(
                    comp_df, y=group_col, x='Value', orientation='h',
                    title=f"Historical {metric_sel} by {group_col}",
                    labels={'Value': metric_sel, group_col: group_col},
                    color_discrete_sequence=['#9467bd']
                )
                st.plotly_chart(fig_comp, use_container_width=True)
                
            # 6. Statistical Significance
            st.markdown("---")
            st.subheader("6. Non-Parametric Significance Testing (Kruskal-Wallis)")
            st.info("💡 Casualty data heavily violates normal distribution assumptions due to extreme skew. A standard ANOVA is statistically invalid. We use the Kruskal-Wallis H-test (a non-parametric method) to test if distributions significantly differ across groupings.")
            
            if st.button("Run Kruskal-Wallis Test on Total Casualties"):
                if 'total_casualties' in avail_vars and len(filtered_df.dropna(subset=['total_casualties', group_col])) > 0:
                    clean_test = filtered_df.dropna(subset=['total_casualties', group_col])
                    # Get groups
                    groups = [group['total_casualties'].values for name, group in clean_test.groupby(group_col)]
                    if len(groups) > 1:
                        h_stat, p_val = stats.kruskal(*groups)
                        st.write(f"**H-Statistic:** {h_stat:.2f}")
                        st.write(f"**P-Value:** {p_val:.4e}")
                        if p_val < 0.05:
                            st.success(f"**Result:** P-value < 0.05. The observed relationship is statistically significant. Historical casualties are associated with the {group_col} category, showing different underlying distributions.")
                        else:
                            st.warning("**Result:** P-value >= 0.05. No statistically significant difference in casualty distributions across these groups was observed.")
                    else:
                        st.warning("Not enough groups to perform test.")
                else:
                    st.warning("Insufficient data to run test.")

elif page == "Data Explorer":
    st.header("Data Explorer")
    st.warning("⚠️ **GTD Data Warning:** GTD records reflect information available in open sources and may contain uncertainty, missing values, or conflicting reports. Data should be interpreted with appropriate analytical caution.")
    
    if len(filtered_df) == 0:
        st.warning("No data available for the selected filters.")
    else:
        # 1. Dataset Dimensions & Memory
        st.subheader("1. Dataset Dimensions")
        col_d1, col_d2, col_d3 = st.columns(3)
        col_d1.metric("Rows (Incidents)", f"{len(filtered_df):,}")
        col_d2.metric("Columns", f"{len(filtered_df.columns):,}")
        
        # Calculate memory usage
        mem_bytes = filtered_df.memory_usage(deep=True).sum()
        mem_mb = mem_bytes / (1024 * 1024)
        col_d3.metric("Memory Usage", f"{mem_mb:.2f} MB")
        
        # Define Column Categories for Selection
        col_categories = {
            "Incident": ['Event_ID', 'year', 'Month', 'Day', 'decade', 'Success', 'successful_incident', 'Suicide', 'suicide_incident', 'Multiple_Attack', 'Claimed'],
            "Geography": ['Country', 'Region', 'State', 'City', 'Latitude', 'Longitude'],
            "Attack": ['AttackType'],
            "Target": ['TargetType', 'TargetSubType', 'Target_Nationality'],
            "Casualty": ['Killed', 'Wounded', 'total_casualties', 'has_fatalities', 'Property_Damage', 'Property_Damage_Extent', 'Hostage_Kidnapping', 'Total_Hostages'],
            "Perpetrator/Group": ['Group_Name', 'Terrorists_Killed', 'Terrorists_Wounded'],
            "Weapon": ['WeaponType', 'WeaponSubType'],
            "Additional metadata": ['Country_ID', 'Region_ID', 'AttackType_ID', 'TargetType_ID', 'TargetSubType_ID', 'WeaponType_ID', 'Logistics_Int', 'Ideology_Int', 'Misc_Int', 'Any_Int']
        }
        
        # 3. Choose visible columns
        st.subheader("2. Column Selection")
        selected_cats = st.multiselect(
            "Select Column Categories to View:",
            options=list(col_categories.keys()),
            default=["Incident", "Geography", "Attack", "Target", "Casualty"]
        )
        
        visible_cols = []
        for cat in selected_cats:
            # Only add columns that actually exist in the dataframe
            valid_cols_for_cat = [c for c in col_categories[cat] if c in filtered_df.columns]
            visible_cols.extend(valid_cols_for_cat)
            
        if not visible_cols:
            st.info("Please select at least one category to display data.")
        else:
            display_df = filtered_df[visible_cols].copy()
            
            # 4. Search/Filtering (Global text search)
            st.subheader("3. Data Table")
            search_query = st.text_input("Search (Text-based columns):", placeholder="e.g. Baghdad, Bombing...")
            if search_query:
                # Filter rows where any string column contains the query (case insensitive)
                str_cols = display_df.select_dtypes(include=['object', 'string']).columns
                if len(str_cols) > 0:
                    mask = display_df[str_cols].apply(lambda x: x.str.contains(search_query, case=False, na=False)).any(axis=1)
                    display_df = display_df[mask]
                    st.caption(f"Search results: {len(display_df):,} matching rows.")
                else:
                    st.caption("No text columns available to search.")
            
            st.dataframe(display_df, use_container_width=True)
            
            # 7. CSV Download
            csv = display_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Currently Filtered Dataset (CSV)",
                data=csv,
                file_name='gtd_filtered_subset.csv',
                mime='text/csv',
            )
            
        # 5. Missing Value Summary
        st.subheader("4. Missing Value Summary")
        missing_counts = filtered_df.isnull().sum()
        missing_pct = (missing_counts / len(filtered_df)) * 100
        missing_df = pd.DataFrame({'Missing Values': missing_counts, 'Percentage (%)': missing_pct})
        missing_df = missing_df[missing_df['Missing Values'] > 0].sort_values('Percentage (%)', ascending=False)
        
        if missing_df.empty:
            st.success("No missing values in the current subset!")
        else:
            st.dataframe(missing_df.style.format({'Percentage (%)': '{:.2f}%'}), use_container_width=True)
            
        # 6. Descriptive Statistics
        st.subheader("5. Descriptive Statistics")
        st.write("Summary statistics for numeric columns in the current subset.")
        num_cols = filtered_df.select_dtypes(include=['number']).columns
        if len(num_cols) > 0:
            st.dataframe(filtered_df[num_cols].describe().T, use_container_width=True)
        else:
            st.info("No numeric columns available.")

elif page == "Project Methodology":
    st.header("Project Methodology")
    st.markdown("This dashboard implements a rigorous end-to-end data science pipeline, designed to securely load, sanitize, and analyze the Global Terrorism Database.")
    
    st.markdown("""
    <div style="font-family: monospace, 'Courier New', Courier; line-height: 1.2; font-size: 14px; white-space: pre; background-color: #1E1E1E; padding: 15px; border-radius: 5px; color: #D4D4D4; overflow-x: auto;">
                 GTD DATASET
                      │
                      ▼
               DATA VALIDATION
                      │
                      ▼
                DATA CLEANING
                      │
                      ▼
             FEATURE ENGINEERING
                      │
          ┌───────────┴───────────┐
          ▼                       ▼
     STATISTICAL               MACHINE
      ANALYSIS                 LEARNING
          │                       │
          │                  ┌────┴────┐
          │                  ▼         ▼
          │               K-MEANS     PCA
          │                  │
          └──────────┬───────┘
                     ▼
                INTERACTIVE
                 DASHBOARD
                     │
          ┌──────────┼──────────┐
          ▼          ▼          ▼
       TRENDS    GEOGRAPHY  CASUALTIES
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### Pipeline Breakdown
    1. **Data Validation:** Initial extraction and integrity checks on the raw dataset. Rejects malformed structures and guarantees core columns exist.
    2. **Data Cleaning:** Imputes missing variables, converts negative casualty placeholders (-9, -99) into `NaN` (preserving historical averages), and standardizes categorical text.
    3. **Feature Engineering:** Derives composite variables (like `total_casualties`), temporal scales (decades, months), and geospatial boundaries ([-90, 90] Latitude constraints).
    4. **Statistical Analysis & ML:** Employs Spearman correlations for impact assessment, and Unsupervised K-Means Clustering combined with PCA (Principal Component Analysis) to group historical incident topologies without hallucinating target features.
    5. **Interactive Dashboard:** Feeds fully-sanitized data frames natively into Plotly WebGL engines, pre-aggregating 180,000+ points structurally before frontend rendering.
    """)

elif page == "About":
    st.header("About Project")
    st.markdown("""
    ### AI-Based Military Intelligence & Threat Analysis Dashboard
    
    **Purpose:**
    Historical terrorism data analysis using machine learning and interactive visualization.
    
    **Dataset:**
    Global Terrorism Database (GTD), START/University of Maryland.
    
    **Methods:**
    * Data preprocessing
    * Exploratory Data Analysis
    * Statistical analysis
    * Interactive visualization
    * K-Means clustering
    * PCA
    
    ---
    ### About Student
    **Ashwin Roger Baxla**  
    Student at IIIT Naya Raipur. Passionate about applying machine learning, data science, and statistical analysis to solve complex intelligence and real-world analytical problems.
    
    [LinkedIn Profile](https://www.linkedin.com/in/ashwin-roger-baxla-738343366/)
    """)
