"""
Utility helper functions for the healthcare analytics platform
"""
import pandas as pd
import numpy as np
from datetime import datetime
import streamlit as st


def calculate_age(birthdate):
    """Calculate age from birthdate"""
    if pd.isna(birthdate):
        return None
    if isinstance(birthdate, str):
        birthdate = pd.to_datetime(birthdate)
    today = datetime.now()
    return today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))


def format_currency(value):
    """Format value as currency"""
    if pd.isna(value):
        return "N/A"
    return f"${value:,.2f}"


def format_percentage(value):
    """Format value as percentage"""
    if pd.isna(value):
        return "N/A"
    return f"{value:.1f}%"


def get_data_quality_score(df):
    """Calculate overall data quality score"""
    if df is None or len(df) == 0:
        return 0
    
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = df.isna().sum().sum()
    completeness = ((total_cells - missing_cells) / total_cells) * 100
    
    return round(completeness, 2)


def detect_outliers_iqr(series, multiplier=1.5):
    """Detect outliers using IQR method"""
    Q1 = series.quantile(0.25)
    Q3 = series.quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - multiplier * IQR
    upper_bound = Q3 + multiplier * IQR
    return (series < lower_bound) | (series > upper_bound)


def detect_outliers_zscore(series, threshold=3):
    """Detect outliers using Z-score method"""
    z_scores = np.abs((series - series.mean()) / series.std())
    return z_scores > threshold


def standardize_gender(gender):
    """Standardize gender values"""
    if pd.isna(gender):
        return None
    gender = str(gender).strip().upper()
    if gender in ['M', 'MALE']:
        return 'Male'
    elif gender in ['F', 'FEMALE']:
        return 'Female'
    else:
        return 'Other'


def standardize_encounter_class(encounter_class):
    """Standardize encounter class values"""
    if pd.isna(encounter_class):
        return None
    encounter_class = str(encounter_class).strip().lower()
    mapping = {
        'ambulatory': 'Ambulatory',
        'emergency': 'Emergency',
        'inpatient': 'Inpatient',
        'outpatient': 'Outpatient',
    }
    return mapping.get(encounter_class, encounter_class.title())


def create_age_groups(age):
    """Create age groups from age"""
    if pd.isna(age):
        return 'Unknown'
    if age < 18:
        return '0-17'
    elif age < 35:
        return '18-34'
    elif age < 50:
        return '35-49'
    elif age < 65:
        return '50-64'
    else:
        return '65+'


def calculate_bmi(weight_kg, height_cm):
    """Calculate BMI from weight and height"""
    if pd.isna(weight_kg) or pd.isna(height_cm) or height_cm == 0:
        return None
    height_m = height_cm / 100
    return weight_kg / (height_m ** 2)


def categorize_bmi(bmi):
    """Categorize BMI into standard categories"""
    if pd.isna(bmi):
        return 'Unknown'
    if bmi < 18.5:
        return 'Underweight'
    elif bmi < 25:
        return 'Normal'
    elif bmi < 30:
        return 'Overweight'
    else:
        return 'Obese'


def display_metric_card(title, value, delta=None, help_text=None):
    """Display a metric card in Streamlit"""
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.metric(label=title, value=value, delta=delta, help=help_text)


def create_summary_stats(df, numeric_cols=None):
    """Create summary statistics for a dataframe"""
    if numeric_cols is None:
        numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    summary = pd.DataFrame({
        'Count': df[numeric_cols].count(),
        'Mean': df[numeric_cols].mean(),
        'Std': df[numeric_cols].std(),
        'Min': df[numeric_cols].min(),
        '25%': df[numeric_cols].quantile(0.25),
        'Median': df[numeric_cols].median(),
        '75%': df[numeric_cols].quantile(0.75),
        'Max': df[numeric_cols].max(),
    })
    
    return summary.round(2)


def get_missing_data_summary(df):
    """Get summary of missing data"""
    missing_count = df.isna().sum()
    missing_percent = (missing_count / len(df)) * 100
    
    summary = pd.DataFrame({
        'Column': missing_count.index,
        'Missing Count': missing_count.values,
        'Missing %': missing_percent.values
    })
    
    summary = summary[summary['Missing Count'] > 0].sort_values('Missing Count', ascending=False)
    return summary


def load_data_with_cache(file_path, cache_key):
    """Load data with Streamlit caching"""
    @st.cache_data
    def _load_data(path):
        try:
            return pd.read_csv(path)
        except Exception as e:
            st.error(f"Error loading data: {e}")
            return None
    
    return _load_data(file_path)


def export_to_csv(df, filename):
    """Export dataframe to CSV for download"""
    return df.to_csv(index=False).encode('utf-8')


def calculate_readmission_rate(encounters_df):
    """Calculate 30-day readmission rate"""
    if 'readmitted_30d' not in encounters_df.columns:
        return None
    
    total = encounters_df['readmitted_30d'].notna().sum()
    readmitted = encounters_df['readmitted_30d'].sum()
    
    if total == 0:
        return 0
    
    return (readmitted / total) * 100


def identify_high_cost_patients(encounters_df, threshold_percentile=90):
    """Identify high-cost patients"""
    if 'total_cost' not in encounters_df.columns or 'patient_id' not in encounters_df.columns:
        return pd.DataFrame()
    
    patient_costs = encounters_df.groupby('patient_id')['total_cost'].sum().reset_index()
    threshold = patient_costs['total_cost'].quantile(threshold_percentile / 100)
    
    high_cost = patient_costs[patient_costs['total_cost'] >= threshold]
    return high_cost.sort_values('total_cost', ascending=False)


def calculate_length_of_stay(start_date, end_date):
    """Calculate length of stay in days"""
    if pd.isna(start_date) or pd.isna(end_date):
        return None
    
    if isinstance(start_date, str):
        start_date = pd.to_datetime(start_date)
    if isinstance(end_date, str):
        end_date = pd.to_datetime(end_date)
    
    return (end_date - start_date).days


def get_color_scale(value, min_val, max_val, reverse=False):
    """Get color based on value in range"""
    if pd.isna(value):
        return '#CCCCCC'
    
    normalized = (value - min_val) / (max_val - min_val) if max_val != min_val else 0.5
    
    if reverse:
        normalized = 1 - normalized
    
    if normalized < 0.33:
        return '#FF6B6B'  # Red
    elif normalized < 0.67:
        return '#FFD93D'  # Yellow
    else:
        return '#6BCF7F'  # Green
