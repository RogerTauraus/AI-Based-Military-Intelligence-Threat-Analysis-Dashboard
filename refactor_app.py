import sys

with open("app.py", "r") as f:
    content = f.read()
    
# Import analysis
if "import src.analysis as analysis" not in content:
    content = content.replace("import src.config as config", "import src.config as config\nimport src.analysis as analysis")

# 1. Overview KPIs
content = content.replace(
    "total_incidents = len(filtered_df)",
    "total_incidents = analysis.get_incident_counts(filtered_df)"
)
old_cas = """    cas_totals = {}
    if 'Killed' in cols:
        cas_totals['Killed'] = int(filtered_df['Killed'].sum())
    if 'Wounded' in cols:
        cas_totals['Wounded'] = int(filtered_df['Wounded'].sum())
    if 'total_casualties' in cols:
        cas_totals['Total_Casualties'] = int(filtered_df['total_casualties'].sum())"""
new_cas = """    cas_totals = analysis.get_casualty_totals(filtered_df)
    cas_totals = {k: int(v) for k, v in cas_totals.items()}"""
content = content.replace(old_cas, new_cas)

# 2. Trend Analysis
old_trend = """        trend_df = filtered_df.groupby('year').size().reset_index(name='Incident Count')"""
new_trend = """        trend_df = analysis.get_yearly_trends(filtered_df)"""
content = content.replace(old_trend, new_trend)

old_trend_cas = """        cas_trend = {}
        if 'Killed' in filtered_df.columns: cas_trend['Fatalities'] = pd.NamedAgg(column='Killed', aggfunc='sum')
        if 'Wounded' in filtered_df.columns: cas_trend['Injuries'] = pd.NamedAgg(column='Wounded', aggfunc='sum')
        if 'total_casualties' in filtered_df.columns: cas_trend['Total Casualties'] = pd.NamedAgg(column='total_casualties', aggfunc='sum')
        
        if cas_trend:
            ct_df = filtered_df.groupby('year').agg(**cas_trend).reset_index()
            trend_df = pd.merge(trend_df, ct_df, on='year', how='left')"""
new_trend_cas = """        # Casualty aggregation is now handled by get_yearly_trends inside analysis engine."""
content = content.replace(old_trend_cas, new_trend_cas)

# 3. Geographic Analysis
old_reg = """        region_dist = filtered_df['Region'].value_counts().reset_index()
        region_dist.columns = ['Region', 'Incident Count']
        region_dist = region_dist.sort_values('Incident Count', ascending=True)"""
new_reg = """        region_dist = analysis.get_region_statistics(filtered_df).sort_values('Incident Count', ascending=True)"""
content = content.replace(old_reg, new_reg)

old_ctry = """        country_dist = filtered_df['Country'].value_counts().nlargest(top_n).reset_index()
        country_dist.columns = ['Country', 'Incident Count']
        country_dist = country_dist.sort_values('Incident Count', ascending=True)"""
new_ctry = """        country_dist = analysis.get_country_statistics(filtered_df).head(top_n).sort_values('Incident Count', ascending=True)"""
content = content.replace(old_ctry, new_ctry)

# 4. Attack Analysis
old_att = """            attack_dist = filtered_df['AttackType'].value_counts().reset_index()
            attack_dist.columns = ['Attack Type', 'Incident Count']
            attack_dist = attack_dist.sort_values('Incident Count', ascending=True)"""
new_att = """            attack_dist = analysis.get_attack_statistics(filtered_df)
            attack_dist = attack_dist.rename(columns={'AttackType': 'Attack Type'})
            attack_dist = attack_dist.sort_values('Incident Count', ascending=True)"""
content = content.replace(old_att, new_att)

old_succ = """            succ_attack_df = filtered_df.groupby('AttackType').agg(
                Total_Incidents=('successful_incident', 'count'),
                Successful_Incidents=('successful_incident', 'sum')
            ).reset_index()
            succ_attack_df['Success Rate (%)'] = (succ_attack_df['Successful_Incidents'] / succ_attack_df['Total_Incidents'] * 100).round(2)
            succ_attack_df.columns = ['Attack Type', 'Total Incidents', 'Successful Incidents', 'Success Rate (%)']
            succ_attack_df = succ_attack_df.sort_values('Success Rate (%)', ascending=True)"""
new_succ = """            succ_attack_df = analysis.get_attack_statistics(filtered_df).rename(columns={'AttackType': 'Attack Type'})
            succ_attack_df = succ_attack_df.sort_values('Success Rate (%)', ascending=True)"""
content = content.replace(old_succ, new_succ)

# 5. Target Analysis
old_targ = """            target_dist = filtered_df['TargetType'].value_counts().reset_index()
            target_dist.columns = ['Target Type', 'Incident Count']
            target_dist = target_dist.sort_values('Incident Count', ascending=True)"""
new_targ = """            target_dist = analysis.get_target_statistics(filtered_df)
            target_dist = target_dist.rename(columns={'TargetType': 'Target Type'})
            target_dist = target_dist.sort_values('Incident Count', ascending=True)"""
content = content.replace(old_targ, new_targ)

# 6. Casualty Analysis
old_cas_avg = """            avg_cas = filtered_df.groupby('AttackType')['total_casualties'].mean().reset_index()
            avg_cas.columns = ['Attack Type', 'Average Casualties']
            avg_cas = avg_cas.sort_values('Average Casualties', ascending=True)"""
new_cas_avg = """            avg_cas = analysis.get_casualty_statistics(filtered_df, 'AttackType').rename(columns={'AttackType': 'Attack Type'})
            if 'Average Total Casualties' in avg_cas.columns:
                avg_cas = avg_cas.rename(columns={'Average Total Casualties': 'Average Casualties'}).sort_values('Average Casualties', ascending=True)
            else:
                avg_cas = pd.DataFrame(columns=['Attack Type', 'Average Casualties'])"""
content = content.replace(old_cas_avg, new_cas_avg)

old_reg_cas = """            reg_cas = filtered_df.groupby('Region')['total_casualties'].sum().reset_index()
            reg_cas.columns = ['Region', 'Total Casualties']
            reg_cas = reg_cas.sort_values('Total Casualties', ascending=True)"""
new_reg_cas = """            reg_cas = analysis.get_region_statistics(filtered_df)
            if 'Total Casualties' in reg_cas.columns:
                reg_cas = reg_cas[['Region', 'Total Casualties']].sort_values('Total Casualties', ascending=True)
            else:
                reg_cas = pd.DataFrame(columns=['Region', 'Total Casualties'])"""
content = content.replace(old_reg_cas, new_reg_cas)

# 7. Weapon Analysis
old_weap = """        weap_dist = filtered_df['WeaponType'].value_counts().reset_index()
        weap_dist.columns = ['Weapon Category', 'Incident Count']
        weap_dist = weap_dist.sort_values('Incident Count', ascending=True)"""
new_weap = """        weap_dist = analysis.get_weapon_statistics(filtered_df)
        weap_dist = weap_dist.rename(columns={'WeaponType': 'Weapon Category'})
        weap_dist = weap_dist.sort_values('Incident Count', ascending=True)"""
content = content.replace(old_weap, new_weap)

# 8. Statistical Analysis (Correlation)
old_corr = """            corr_matrix = filtered_df[avail_vars].corr(method='spearman')"""
new_corr = """            corr_matrix = analysis.get_correlation_matrix(filtered_df, method='spearman')"""
content = content.replace(old_corr, new_corr)

with open("app.py", "w") as f:
    f.write(content)
