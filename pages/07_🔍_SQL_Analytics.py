"""
SQL Analytics Page
Live SQL queries and ad-hoc analysis
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent / 'src'))
from database.sql_engine import get_sql_engine

st.set_page_config(page_title="SQL Analytics", page_icon="🔍", layout="wide")

st.title("🔍 SQL Analytics & Live Queries")
st.markdown("Execute SQL queries and perform ad-hoc analysis")

# Check if data is loaded
if not st.session_state.get('data_generated', False):
    st.warning("⚠ No data loaded. Please generate or load data from the home page.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    st.stop()

# Initialize SQL engine
if 'sql_engine' not in st.session_state:
    engine = get_sql_engine()
    # Load data into database
    with st.spinner("Loading data into SQL database..."):
        engine.load_data_from_csv()
    st.session_state.sql_engine = engine
    st.success("✓ Data loaded into SQL database")

engine = st.session_state.sql_engine

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["🔍 Live Query", "📊 Pre-built Queries", "📈 Query Results", "📝 Query History"])

with tab1:
    st.markdown("### Live SQL Query Editor")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### Write Your Query")
        
        # Query templates
        query_templates = {
            "Select All Patients": "SELECT * FROM patients LIMIT 100",
            "High Cost Encounters": """SELECT 
    patient_id, 
    encounter_id, 
    total_cost, 
    encounter_class
FROM encounters 
WHERE total_cost > 5000 
ORDER BY total_cost DESC 
LIMIT 20""",
            "Readmission Analysis": """SELECT 
    encounter_class,
    COUNT(*) as total,
    SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) as readmissions,
    ROUND(100.0 * SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) as rate
FROM encounters
WHERE readmitted_30d IS NOT NULL
GROUP BY encounter_class""",
            "Patient Demographics": """SELECT 
    gender,
    COUNT(*) as count,
    AVG(age) as avg_age,
    MIN(age) as min_age,
    MAX(age) as max_age
FROM patients
GROUP BY gender""",
            "Top Conditions": """SELECT 
    description,
    COUNT(*) as patient_count
FROM conditions
GROUP BY description
ORDER BY patient_count DESC
LIMIT 10""",
            "Cost by Department": """SELECT 
    department,
    COUNT(*) as encounters,
    AVG(total_cost) as avg_cost,
    SUM(total_cost) as total_cost
FROM encounters
WHERE department IS NOT NULL
GROUP BY department
ORDER BY total_cost DESC"""
        }
        
        selected_template = st.selectbox(
            "Load Query Template",
            ["Custom Query"] + list(query_templates.keys())
        )
        
        if selected_template != "Custom Query":
            default_query = query_templates[selected_template]
        else:
            default_query = "SELECT * FROM patients LIMIT 10"
        
        sql_query = st.text_area(
            "SQL Query",
            value=default_query,
            height=200,
            help="Write your SQL query here. Use standard SQLite syntax."
        )
        
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            if st.button("▶️ Execute Query", type="primary", use_container_width=True):
                with st.spinner("Executing query..."):
                    result = engine.execute_query(sql_query)
                    
                    if result is not None:
                        st.session_state.last_query_result = result
                        st.session_state.last_query = sql_query
                        st.success(f"✓ Query executed successfully! ({len(result)} rows)")
                        st.rerun()
                    else:
                        st.error("✗ Query failed. Check syntax and try again.")
        
        with col_b:
            if st.button("🔄 Clear Query", use_container_width=True):
                st.rerun()
        
        with col_c:
            if st.button("📋 Format Query", use_container_width=True):
                # Simple formatting
                formatted = sql_query.upper().replace(',', ',\n    ')
                st.code(formatted, language='sql')
    
    with col2:
        st.markdown("#### Database Schema")
        
        tables = engine.get_all_tables()
        
        for table in tables:
            with st.expander(f"📊 {table}"):
                table_info = engine.get_table_info(table)
                count = engine.get_table_count(table)
                
                st.metric("Row Count", f"{count:,}")
                st.markdown("**Columns:**")
                
                for _, row in table_info.iterrows():
                    st.text(f"• {row['name']} ({row['type']})")
        
        st.markdown("---")
        st.markdown("#### Quick Stats")
        
        for table in tables:
            count = engine.get_table_count(table)
            st.metric(table.title(), f"{count:,}")
    
    # Display last query result
    if 'last_query_result' in st.session_state:
        st.markdown("---")
        st.markdown("### Query Results")
        
        result_df = st.session_state.last_query_result
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Rows Returned", len(result_df))
        with col2:
            st.metric("Columns", len(result_df.columns))
        with col3:
            memory_mb = result_df.memory_usage(deep=True).sum() / 1024**2
            st.metric("Memory", f"{memory_mb:.2f} MB")
        
        st.dataframe(result_df, use_container_width=True, height=400)
        
        # Download results
        csv = result_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Results (CSV)",
            data=csv,
            file_name="query_results.csv",
            mime="text/csv"
        )

with tab2:
    st.markdown("### Pre-built Analytical Queries")
    
    query_type = st.selectbox(
        "Select Analysis Type",
        [
            "High-Cost Patients",
            "Readmission Analysis",
            "Condition Prevalence",
            "Medication Usage",
            "Cost Trends",
            "Patient Cohort Analysis",
            "Department Performance",
            "Comorbidity Analysis"
        ]
    )
    
    if query_type == "High-Cost Patients":
        st.markdown("#### Top High-Cost Patients")
        limit = st.slider("Number of patients", 5, 50, 10)
        
        if st.button("Run Analysis", type="primary"):
            with st.spinner("Analyzing..."):
                result = engine.get_high_cost_patients(limit=limit)
                
                if result is not None:
                    st.dataframe(result, use_container_width=True)
                    
                    # Visualization
                    fig = px.bar(
                        result,
                        x='patient_name',
                        y='total_cost',
                        color='encounter_count',
                        title='High-Cost Patients',
                        labels={'total_cost': 'Total Cost ($)', 'patient_name': 'Patient'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
    
    elif query_type == "Readmission Analysis":
        st.markdown("#### 30-Day Readmission Analysis")
        
        if st.button("Run Analysis", type="primary"):
            with st.spinner("Analyzing..."):
                result = engine.get_readmission_analysis()
                
                if result is not None:
                    st.dataframe(result, use_container_width=True)
                    
                    # Visualization
                    fig = px.bar(
                        result,
                        x='encounter_class',
                        y='readmission_rate',
                        color='readmission_rate',
                        title='Readmission Rate by Encounter Class',
                        labels={'readmission_rate': 'Readmission Rate (%)', 'encounter_class': 'Encounter Class'},
                        color_continuous_scale='Reds'
                    )
                    st.plotly_chart(fig, use_container_width=True)
    
    elif query_type == "Condition Prevalence":
        st.markdown("#### Most Common Conditions")
        limit = st.slider("Number of conditions", 5, 20, 10)
        
        if st.button("Run Analysis", type="primary"):
            with st.spinner("Analyzing..."):
                result = engine.get_condition_prevalence(limit=limit)
                
                if result is not None:
                    st.dataframe(result, use_container_width=True)
                    
                    # Visualization
                    fig = px.bar(
                        result,
                        x='patient_count',
                        y='description',
                        orientation='h',
                        title='Top Conditions by Patient Count',
                        labels={'patient_count': 'Patient Count', 'description': 'Condition'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
    
    elif query_type == "Medication Usage":
        st.markdown("#### Most Prescribed Medications")
        limit = st.slider("Number of medications", 5, 20, 10)
        
        if st.button("Run Analysis", type="primary"):
            with st.spinner("Analyzing..."):
                result = engine.get_medication_usage(limit=limit)
                
                if result is not None:
                    st.dataframe(result, use_container_width=True)
                    
                    # Visualization
                    fig = px.bar(
                        result,
                        x='prescription_count',
                        y='description',
                        orientation='h',
                        color='avg_cost',
                        title='Top Medications by Prescription Count',
                        labels={'prescription_count': 'Prescriptions', 'description': 'Medication'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
    
    elif query_type == "Cost Trends":
        st.markdown("#### Healthcare Cost Trends Over Time")
        
        if st.button("Run Analysis", type="primary"):
            with st.spinner("Analyzing..."):
                result = engine.get_cost_trends_by_month()
                
                if result is not None:
                    st.dataframe(result, use_container_width=True)
                    
                    # Visualization
                    fig = go.Figure()
                    
                    fig.add_trace(go.Scatter(
                        x=result['month'],
                        y=result['total_cost'],
                        name='Total Cost',
                        line=dict(color='#e74c3c', width=2)
                    ))
                    
                    fig.add_trace(go.Scatter(
                        x=result['month'],
                        y=result['avg_cost'],
                        name='Average Cost',
                        line=dict(color='#3498db', width=2),
                        yaxis='y2'
                    ))
                    
                    fig.update_layout(
                        title='Cost Trends Over Time',
                        xaxis_title='Month',
                        yaxis_title='Total Cost ($)',
                        yaxis2=dict(
                            title='Average Cost ($)',
                            overlaying='y',
                            side='right'
                        ),
                        hovermode='x unified'
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
    
    elif query_type == "Patient Cohort Analysis":
        st.markdown("#### Patient Cohort Analysis by Age")
        
        col1, col2 = st.columns(2)
        with col1:
            age_min = st.number_input("Minimum Age", 0, 100, 18)
        with col2:
            age_max = st.number_input("Maximum Age", 0, 120, 65)
        
        if st.button("Run Analysis", type="primary"):
            with st.spinner("Analyzing..."):
                result = engine.get_patient_cohort_analysis(age_min, age_max)
                
                if result is not None:
                    st.dataframe(result, use_container_width=True)
                    
                    # Visualization
                    fig = px.bar(
                        result,
                        x='gender',
                        y='patient_count',
                        color='avg_cost',
                        title=f'Patient Cohort Analysis (Age {age_min}-{age_max})',
                        labels={'patient_count': 'Patient Count', 'gender': 'Gender'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
    
    elif query_type == "Department Performance":
        st.markdown("#### Department Performance Metrics")
        
        if st.button("Run Analysis", type="primary"):
            with st.spinner("Analyzing..."):
                result = engine.get_department_performance()
                
                if result is not None:
                    st.dataframe(result, use_container_width=True)
                    
                    # Visualization
                    fig = px.scatter(
                        result,
                        x='avg_cost',
                        y='avg_los',
                        size='encounter_count',
                        color='readmissions',
                        hover_data=['department'],
                        title='Department Performance: Cost vs Length of Stay',
                        labels={
                            'avg_cost': 'Average Cost ($)',
                            'avg_los': 'Average Length of Stay (days)',
                            'encounter_count': 'Encounters'
                        }
                    )
                    st.plotly_chart(fig, use_container_width=True)
    
    elif query_type == "Comorbidity Analysis":
        st.markdown("#### Common Comorbidities")
        
        if st.button("Run Analysis", type="primary"):
            with st.spinner("Analyzing..."):
                result = engine.get_comorbidity_analysis()
                
                if result is not None:
                    st.dataframe(result, use_container_width=True)
                    
                    # Visualization
                    fig = px.bar(
                        result.head(10),
                        x='patient_count',
                        y='condition_1',
                        color='condition_2',
                        orientation='h',
                        title='Top Comorbidity Pairs',
                        labels={'patient_count': 'Patient Count', 'condition_1': 'Primary Condition'}
                    )
                    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.markdown("### Query Results Visualization")
    
    if 'last_query_result' in st.session_state:
        result_df = st.session_state.last_query_result
        
        st.markdown(f"**Last Query:** `{st.session_state.get('last_query', 'N/A')}`")
        
        # Auto-detect numeric columns for visualization
        numeric_cols = result_df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = result_df.select_dtypes(include=['object']).columns.tolist()
        
        if len(numeric_cols) > 0 and len(categorical_cols) > 0:
            st.markdown("#### Create Visualization")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                chart_type = st.selectbox(
                    "Chart Type",
                    ["Bar Chart", "Line Chart", "Scatter Plot", "Pie Chart", "Box Plot"]
                )
            
            with col2:
                x_col = st.selectbox("X-axis", categorical_cols + numeric_cols)
            
            with col3:
                y_col = st.selectbox("Y-axis", numeric_cols)
            
            if st.button("Generate Chart"):
                if chart_type == "Bar Chart":
                    fig = px.bar(result_df, x=x_col, y=y_col)
                elif chart_type == "Line Chart":
                    fig = px.line(result_df, x=x_col, y=y_col)
                elif chart_type == "Scatter Plot":
                    fig = px.scatter(result_df, x=x_col, y=y_col)
                elif chart_type == "Pie Chart":
                    fig = px.pie(result_df, names=x_col, values=y_col)
                elif chart_type == "Box Plot":
                    fig = px.box(result_df, x=x_col, y=y_col)
                
                st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Execute a query to see results here")

with tab4:
    st.markdown("### Query Execution History")
    
    history = engine.get_query_history()
    
    if len(history) > 0:
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Queries", len(history))
        
        with col2:
            successful = len(history[history['status'] == 'success'])
            st.metric("Successful", successful)
        
        with col3:
            failed = len(history[history['status'] == 'failed'])
            st.metric("Failed", failed)
        
        with col4:
            avg_time = history[history['status'] == 'success']['execution_time'].mean()
            st.metric("Avg Time", f"{avg_time:.2f}s")
        
        st.markdown("---")
        
        # Display history
        st.dataframe(
            history.sort_values('timestamp', ascending=False),
            use_container_width=True,
            height=400
        )
        
        # Download history
        csv = history.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Query History",
            data=csv,
            file_name="query_history.csv",
            mime="text/csv"
        )
    else:
        st.info("No query history yet. Execute some queries to see history.")

# Footer
st.markdown("---")
st.caption("💡 Tip: Use EXPLAIN QUERY PLAN before your query to see execution plan")
