"""
Analytics Page
Interactive healthcare analytics and visualizations
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys
import numpy as np

sys.path.append(str(Path(__file__).parent.parent / 'src'))
from utils.helpers import (
    format_currency, format_percentage, calculate_readmission_rate,
    identify_high_cost_patients, create_age_groups
)

st.set_page_config(page_title="Analytics", page_icon="📈", layout="wide")

st.title("📈 Healthcare Analytics")
st.markdown("Interactive visualizations and insights")

# Check if data is loaded
if not st.session_state.get('data_generated', False):
    st.warning("⚠ No data loaded. Please generate or load data from the home page.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    st.stop()

# Get data
patients_df = st.session_state.patients_df
encounters_df = st.session_state.encounters_df
conditions_df = st.session_state.conditions_df
medications_df = st.session_state.medications_df
observations_df = st.session_state.observations_df

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["👥 Patient Analytics", "💰 Cost Analytics", "🏥 Clinical Analytics", "📊 Trends"])

with tab1:
    st.markdown("### Patient Demographics & Patterns")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Patients", f"{len(patients_df):,}")
    
    with col2:
        if 'age' in patients_df.columns:
            avg_age = patients_df['age'].mean()
            st.metric("Average Age", f"{avg_age:.1f} years")
    
    with col3:
        if 'gender' in patients_df.columns:
            gender_counts = patients_df['gender'].value_counts()
            if len(gender_counts) > 0:
                dominant_gender = gender_counts.index[0]
                st.metric("Dominant Gender", dominant_gender)
    
    with col4:
        encounters_per_patient = len(encounters_df) / len(patients_df)
        st.metric("Avg Encounters/Patient", f"{encounters_per_patient:.1f}")
    
    st.markdown("---")
    
    # Demographics visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Age Distribution")
        if 'age' in patients_df.columns:
            # Create age groups
            patients_df['age_group'] = patients_df['age'].apply(create_age_groups)
            age_group_counts = patients_df['age_group'].value_counts().sort_index()
            
            fig = px.bar(
                x=age_group_counts.index,
                y=age_group_counts.values,
                labels={'x': 'Age Group', 'y': 'Count'},
                color=age_group_counts.values,
                color_continuous_scale='Blues'
            )
            fig.update_layout(showlegend=False, height=350)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Gender Distribution")
        if 'gender' in patients_df.columns:
            gender_counts = patients_df['gender'].value_counts()
            
            fig = px.pie(
                values=gender_counts.values,
                names=gender_counts.index,
                hole=0.4
            )
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)
    
    # Geographic distribution
    if 'state' in patients_df.columns:
        st.markdown("#### Geographic Distribution")
        state_counts = patients_df['state'].value_counts().head(10)
        
        fig = px.bar(
            x=state_counts.index,
            y=state_counts.values,
            labels={'x': 'State', 'y': 'Patient Count'},
            color=state_counts.values,
            color_continuous_scale='Viridis'
        )
        fig.update_layout(showlegend=False, height=350)
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.markdown("### Healthcare Cost Analysis")
    
    if 'total_cost' in encounters_df.columns:
        # Cost metrics
        total_cost = encounters_df['total_cost'].sum()
        avg_cost = encounters_df['total_cost'].mean()
        median_cost = encounters_df['total_cost'].median()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Cost", format_currency(total_cost))
        
        with col2:
            st.metric("Average Cost", format_currency(avg_cost))
        
        with col3:
            st.metric("Median Cost", format_currency(median_cost))
        
        with col4:
            max_cost = encounters_df['total_cost'].max()
            st.metric("Max Cost", format_currency(max_cost))
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Cost Distribution")
            
            fig = px.histogram(
                encounters_df,
                x='total_cost',
                nbins=50,
                labels={'total_cost': 'Cost ($)'},
                color_discrete_sequence=['#1f77b4']
            )
            fig.update_layout(showlegend=False, height=350)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### Cost by Encounter Class")
            if 'encounter_class' in encounters_df.columns:
                cost_by_class = encounters_df.groupby('encounter_class')['total_cost'].agg(['sum', 'mean', 'count']).reset_index()
                
                fig = px.bar(
                    cost_by_class,
                    x='encounter_class',
                    y='sum',
                    labels={'encounter_class': 'Encounter Class', 'sum': 'Total Cost ($)'},
                    color='mean',
                    color_continuous_scale='Reds'
                )
                fig.update_layout(height=350)
                st.plotly_chart(fig, use_container_width=True)
        
        # High-cost patients
        st.markdown("#### High-Cost Patients")
        high_cost_patients = identify_high_cost_patients(encounters_df, threshold_percentile=90)
        
        if len(high_cost_patients) > 0:
            # Merge with patient data
            high_cost_with_info = high_cost_patients.merge(
                patients_df[['patient_id', 'age', 'gender']],
                on='patient_id',
                how='left'
            )
            
            high_cost_with_info['total_cost_formatted'] = high_cost_with_info['total_cost'].apply(format_currency)
            
            st.dataframe(
                high_cost_with_info[['patient_id', 'age', 'gender', 'total_cost_formatted']].head(10),
                use_container_width=True,
                hide_index=True
            )
    else:
        st.warning("Cost data not available")

with tab3:
    st.markdown("### Clinical Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Top Conditions")
        if 'description' in conditions_df.columns:
            top_conditions = conditions_df['description'].value_counts().head(10)
            
            fig = px.bar(
                x=top_conditions.values,
                y=top_conditions.index,
                orientation='h',
                labels={'x': 'Count', 'y': 'Condition'},
                color=top_conditions.values,
                color_continuous_scale='Reds'
            )
            fig.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Top Medications")
        if 'description' in medications_df.columns:
            top_medications = medications_df['description'].value_counts().head(10)
            
            fig = px.bar(
                x=top_medications.values,
                y=top_medications.index,
                orientation='h',
                labels={'x': 'Count', 'y': 'Medication'},
                color=top_medications.values,
                color_continuous_scale='Blues'
            )
            fig.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    # Readmission analysis
    if 'readmitted_30d' in encounters_df.columns:
        st.markdown("#### Readmission Analysis")
        
        readmission_rate = calculate_readmission_rate(encounters_df)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("30-Day Readmission Rate", format_percentage(readmission_rate))
        
        with col2:
            total_encounters = encounters_df['readmitted_30d'].notna().sum()
            st.metric("Total Encounters", f"{total_encounters:,}")
        
        with col3:
            readmitted = encounters_df['readmitted_30d'].sum()
            st.metric("Readmitted Patients", f"{int(readmitted):,}")
        
        # Readmission by encounter class
        if 'encounter_class' in encounters_df.columns:
            readmission_by_class = encounters_df.groupby('encounter_class')['readmitted_30d'].agg(['sum', 'count', 'mean']).reset_index()
            readmission_by_class['rate'] = (readmission_by_class['mean'] * 100).round(2)
            
            fig = px.bar(
                readmission_by_class,
                x='encounter_class',
                y='rate',
                labels={'encounter_class': 'Encounter Class', 'rate': 'Readmission Rate (%)'},
                color='rate',
                color_continuous_scale='RdYlGn_r'
            )
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)
    
    # Vital signs analysis
    if 'description' in observations_df.columns and 'value' in observations_df.columns:
        st.markdown("#### Vital Signs Trends")
        
        vital_signs = ['Body Weight', 'Body Height', 'Systolic Blood Pressure', 'Heart Rate', 'Body Temperature']
        available_vitals = [v for v in vital_signs if v in observations_df['description'].values]
        
        if available_vitals:
            selected_vital = st.selectbox("Select vital sign", available_vitals)
            
            vital_data = observations_df[observations_df['description'] == selected_vital].copy()
            
            if len(vital_data) > 0:
                fig = px.box(
                    vital_data,
                    y='value',
                    labels={'value': selected_vital},
                    color_discrete_sequence=['#2ecc71']
                )
                fig.update_layout(height=350)
                st.plotly_chart(fig, use_container_width=True)
                
                # Statistics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Mean", f"{vital_data['value'].mean():.2f}")
                with col2:
                    st.metric("Median", f"{vital_data['value'].median():.2f}")
                with col3:
                    st.metric("Min", f"{vital_data['value'].min():.2f}")
                with col4:
                    st.metric("Max", f"{vital_data['value'].max():.2f}")

with tab4:
    st.markdown("### Trends Over Time")
    
    # Encounters over time
    if 'start_date' in encounters_df.columns:
        st.markdown("#### Encounters Over Time")
        
        encounters_df['start_date'] = pd.to_datetime(encounters_df['start_date'])
        encounters_df['year_month'] = encounters_df['start_date'].dt.to_period('M').astype(str)
        
        encounters_by_month = encounters_df.groupby('year_month').size().reset_index(name='count')
        
        fig = px.line(
            encounters_by_month,
            x='year_month',
            y='count',
            labels={'year_month': 'Month', 'count': 'Number of Encounters'},
            markers=True
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    # Cost trends
    if 'total_cost' in encounters_df.columns and 'start_date' in encounters_df.columns:
        st.markdown("#### Cost Trends")
        
        cost_by_month = encounters_df.groupby('year_month')['total_cost'].agg(['sum', 'mean']).reset_index()
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=cost_by_month['year_month'],
            y=cost_by_month['sum'],
            name='Total Cost',
            line=dict(color='#e74c3c', width=2)
        ))
        
        fig.add_trace(go.Scatter(
            x=cost_by_month['year_month'],
            y=cost_by_month['mean'],
            name='Average Cost',
            line=dict(color='#3498db', width=2),
            yaxis='y2'
        ))
        
        fig.update_layout(
            xaxis_title='Month',
            yaxis_title='Total Cost ($)',
            yaxis2=dict(
                title='Average Cost ($)',
                overlaying='y',
                side='right'
            ),
            height=350,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)

# Footer
st.markdown("---")
st.caption("💡 Tip: Use filters and drill-down capabilities to explore specific patient cohorts")
