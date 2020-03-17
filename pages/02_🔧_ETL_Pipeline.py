"""
ETL Pipeline Page
Monitor and execute ETL pipelines for healthcare data
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent / 'src'))
from data_engineering.etl_pipeline import HealthcareETLPipeline

st.set_page_config(page_title="ETL Pipeline", page_icon="🔧", layout="wide")

st.title("🔧 ETL Pipeline")
st.markdown("Extract, Transform, Load pipeline for healthcare data")

# Check if data is loaded
if not st.session_state.get('data_generated', False):
    st.warning("⚠ No data loaded. Please generate or load data from the home page.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    st.stop()

# Initialize pipeline in session state
if 'etl_pipeline' not in st.session_state:
    st.session_state.etl_pipeline = HealthcareETLPipeline()

pipeline = st.session_state.etl_pipeline

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["🚀 Run Pipeline", "📊 Pipeline Status", "📝 Execution Log", "🔗 Data Lineage"])

with tab1:
    st.markdown("### Run ETL Pipeline")
    
    st.info("""
    **ETL Pipeline Process:**
    1. **Extract**: Load raw data from CSV files
    2. **Transform**: Clean, standardize, and enrich data
    3. **Load**: Save processed data to target location
    """)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("#### Select Dataset")
        
        dataset_options = {
            'Patients': 'patients',
            'Encounters': 'encounters',
            'Conditions': 'conditions',
            'Medications': 'medications',
            'Observations': 'observations'
        }
        
        selected_dataset = st.selectbox(
            "Dataset to process",
            list(dataset_options.keys())
        )
        
        dataset_key = dataset_options[selected_dataset]
        
        st.markdown("#### Transformations")
        
        if dataset_key == 'patients':
            st.markdown("""
            - ✅ Standardize gender values
            - ✅ Calculate age from birthdate
            - ✅ Standardize race/ethnicity
            - ✅ Clean contact information
            """)
        elif dataset_key == 'encounters':
            st.markdown("""
            - ✅ Standardize encounter class
            - ✅ Calculate length of stay
            - ✅ Handle negative costs
            - ✅ Parse dates
            """)
        elif dataset_key == 'conditions':
            st.markdown("""
            - ✅ Standardize ICD codes
            - ✅ Clean descriptions
            - ✅ Standardize severity
            """)
        elif dataset_key == 'medications':
            st.markdown("""
            - ✅ Handle negative costs
            - ✅ Parse dates
            - ✅ Standardize frequency
            """)
        
        st.markdown("---")
        
        if st.button(f"🚀 Run Pipeline for {selected_dataset}", type="primary", use_container_width=True):
            with st.spinner(f"Running ETL pipeline for {selected_dataset}..."):
                result = pipeline.run_pipeline(dataset_key)
                
                if result is not None:
                    st.success(f"✓ Pipeline completed successfully!")
                    st.session_state[f'processed_{dataset_key}'] = result
                    st.rerun()
                else:
                    st.error("✗ Pipeline failed. Check execution log for details.")
        
        if st.button("🔄 Run All Pipelines", use_container_width=True):
            with st.spinner("Running ETL pipelines for all datasets..."):
                results = pipeline.run_all_pipelines()
                
                success_count = sum(1 for r in results.values() if r is not None)
                
                if success_count == len(results):
                    st.success(f"✓ All {success_count} pipelines completed successfully!")
                else:
                    st.warning(f"⚠ {success_count}/{len(results)} pipelines completed successfully")
                
                # Update session state
                for key, df in results.items():
                    if df is not None:
                        st.session_state[f'processed_{key}'] = df
                
                st.rerun()
    
    with col2:
        st.markdown("#### Pipeline Visualization")
        
        # Create pipeline flow diagram
        fig = go.Figure()
        
        # Define stages
        stages = ['Extract', 'Transform', 'Load']
        x_positions = [1, 2, 3]
        
        # Add nodes
        for i, stage in enumerate(stages):
            fig.add_trace(go.Scatter(
                x=[x_positions[i]],
                y=[1],
                mode='markers+text',
                marker=dict(size=80, color=['#3498db', '#e74c3c', '#2ecc71'][i]),
                text=[stage],
                textposition='middle center',
                textfont=dict(size=14, color='white'),
                showlegend=False,
                hoverinfo='text',
                hovertext=f'{stage} Stage'
            ))
        
        # Add arrows
        for i in range(len(stages) - 1):
            fig.add_annotation(
                x=x_positions[i+1],
                y=1,
                ax=x_positions[i],
                ay=1,
                xref='x',
                yref='y',
                axref='x',
                ayref='y',
                showarrow=True,
                arrowhead=2,
                arrowsize=1.5,
                arrowwidth=2,
                arrowcolor='#95a5a6'
            )
        
        fig.update_layout(
            title='ETL Pipeline Flow',
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0.5, 3.5]),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0.5, 1.5]),
            height=300,
            plot_bgcolor='white'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Show recent execution
        log_df = pipeline.get_pipeline_log()
        if len(log_df) > 0:
            st.markdown("#### Recent Executions")
            recent = log_df.tail(5).sort_values('timestamp', ascending=False)
            
            for _, row in recent.iterrows():
                status_icon = "✓" if row['status'] == 'success' else "✗"
                status_color = "green" if row['status'] == 'success' else "red"
                
                st.markdown(f"""
                <div style='padding: 0.5rem; margin: 0.5rem 0; border-left: 3px solid {status_color};'>
                    {status_icon} <strong>{row['stage'].title()}</strong> - {row['dataset']} 
                    <br><small>{row['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}</small>
                </div>
                """, unsafe_allow_html=True)

with tab2:
    st.markdown("### Pipeline Status")
    
    summary = pipeline.get_pipeline_summary()
    
    if isinstance(summary, dict):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Executions", summary['total_executions'])
        
        with col2:
            st.metric("Successful", summary['successful'], delta=None)
        
        with col3:
            st.metric("Failed", summary['failed'], delta=None)
        
        with col4:
            st.metric("Datasets Processed", summary['datasets_processed'])
        
        st.markdown("---")
        
        # Success rate chart
        if summary['total_executions'] > 0:
            success_rate = (summary['successful'] / summary['total_executions']) * 100
            
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=success_rate,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Success Rate (%)"},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 50], 'color': "#ffcccc"},
                        {'range': [50, 75], 'color': "#ffffcc"},
                        {'range': [75, 100], 'color': "#ccffcc"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ))
            
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info(summary)

with tab3:
    st.markdown("### Execution Log")
    
    log_df = pipeline.get_pipeline_log()
    
    if len(log_df) > 0:
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            stage_filter = st.multiselect(
                "Filter by stage",
                options=log_df['stage'].unique(),
                default=log_df['stage'].unique()
            )
        
        with col2:
            status_filter = st.multiselect(
                "Filter by status",
                options=log_df['status'].unique(),
                default=log_df['status'].unique()
            )
        
        with col3:
            dataset_filter = st.multiselect(
                "Filter by dataset",
                options=log_df['dataset'].unique(),
                default=log_df['dataset'].unique()
            )
        
        # Apply filters
        filtered_log = log_df[
            (log_df['stage'].isin(stage_filter)) &
            (log_df['status'].isin(status_filter)) &
            (log_df['dataset'].isin(dataset_filter))
        ].sort_values('timestamp', ascending=False)
        
        st.dataframe(filtered_log, use_container_width=True, height=400)
        
        # Download log
        csv = filtered_log.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Execution Log",
            data=csv,
            file_name="etl_execution_log.csv",
            mime="text/csv"
        )
    else:
        st.info("No pipeline executions yet. Run a pipeline to see logs.")

with tab4:
    st.markdown("### Data Lineage")
    
    lineage = pipeline.get_data_lineage()
    
    if lineage:
        for dataset, info in lineage.items():
            with st.expander(f"📊 {dataset.title()} Lineage"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Source Information**")
                    st.text(f"Source: {info.get('source', 'N/A')}")
                    st.text(f"Extracted: {info.get('extracted_at', 'N/A')}")
                    st.text(f"Original Records: {info.get('original_records', 'N/A'):,}")
                    st.text(f"Original Columns: {len(info.get('original_columns', []))}")
                
                with col2:
                    st.markdown("**Target Information**")
                    st.text(f"Target: {info.get('target', 'N/A')}")
                    st.text(f"Loaded: {info.get('loaded_at', 'N/A')}")
                    st.text(f"Final Records: {info.get('final_records', 'N/A'):,}")
                    st.text(f"Final Columns: {len(info.get('final_columns', []))}")
                
                # Show column changes
                if 'original_columns' in info and 'final_columns' in info:
                    original_cols = set(info['original_columns'])
                    final_cols = set(info['final_columns'])
                    
                    added_cols = final_cols - original_cols
                    removed_cols = original_cols - final_cols
                    
                    if added_cols or removed_cols:
                        st.markdown("**Column Changes**")
                        if added_cols:
                            st.success(f"Added: {', '.join(added_cols)}")
                        if removed_cols:
                            st.warning(f"Removed: {', '.join(removed_cols)}")
    else:
        st.info("No data lineage available. Run a pipeline to track data lineage.")

# Footer
st.markdown("---")
st.caption("💡 Tip: Run pipelines regularly to keep processed data up-to-date")
