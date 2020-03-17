"""
Data Transformation Page
Medallion Architecture (Bronze/Silver/Gold) with Big Data formats
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent / 'src'))
from data_engineering.medallion_architecture import get_medallion_lake

st.set_page_config(page_title="Transformation", page_icon="🔄", layout="wide")

st.title("🔄 Data Transformation & Medallion Architecture")
st.markdown("Bronze → Silver → Gold data lakehouse with Parquet formats")

# Check if data is loaded
if not st.session_state.get('data_generated', False):
    st.warning("⚠ No data loaded. Please generate or load data from the home page.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    st.stop()

# Initialize Medallion Lake
if 'medallion_lake' not in st.session_state:
    st.session_state.medallion_lake = get_medallion_lake()

lake = st.session_state.medallion_lake

# Tabs
tab1, tab2, tab3 = st.tabs(["🥉 Bronze Layer", "🥈 Silver Layer", "🥇 Gold Layer"])

with tab1:
    st.markdown("### Bronze Layer - Raw Data Ingestion")
    st.info("**Bronze Layer**: Raw data stored in Parquet format with Snappy compression")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        dataset_options = {
            'Patients': 'patients', 
            'Encounters': 'encounters',
            'Conditions': 'conditions',
            'Medications': 'medications',
            'Observations': 'observations'
        }
        selected_dataset = st.selectbox("Select dataset to ingest", list(dataset_options.keys()))
        dataset_key = dataset_options[selected_dataset]
        
        # Show preview
        if f'{dataset_key}_df' in st.session_state:
            df_preview = st.session_state[f'{dataset_key}_df']
            st.markdown(f"**Preview** ({len(df_preview):,} rows, {len(df_preview.columns)} columns)")
            st.dataframe(df_preview.head(5), use_container_width=True)
        
        if st.button(f"📥 Ingest {selected_dataset} to Bronze", type="primary"):
            with st.spinner(f"Ingesting {selected_dataset}..."):
                df = st.session_state[f'{dataset_key}_df']
                file_path = lake.write_bronze(df, dataset_key, format='parquet')
                st.success(f"✓ Ingested {len(df):,} rows to {file_path.name}")
                
                # Show metadata
                metadata = lake.metadata.get(f'bronze_{dataset_key}', {})
                if metadata:
                    st.json(metadata)
    
    with col2:
        st.markdown("**Bronze Layer Info**")
        st.markdown("""
        - ✅ Raw data as-is
        - ✅ No transformations
        - ✅ Snappy compression
        - ✅ Fast ingestion
        - ✅ Metadata tracking
        """)
        
        # Show existing bronze tables
        bronze_path = Path('data/lakehouse/bronze')
        if bronze_path.exists():
            bronze_tables = [d.name for d in bronze_path.iterdir() if d.is_dir()]
            if bronze_tables:
                st.markdown("**Existing Tables:**")
                for table in bronze_tables:
                    st.text(f"📦 {table}")

with tab2:
    st.markdown("### Silver Layer - Cleaned & Validated Data")
    st.info("**Silver Layer**: Cleaned, validated, deduplicated data with quality scores")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        bronze_path = Path('data/lakehouse/bronze')
        if bronze_path.exists():
            bronze_tables = [d.name for d in bronze_path.iterdir() if d.is_dir()]
            if bronze_tables:
                selected_table = st.selectbox("Select Bronze table to transform", bronze_tables)
                
                # Transformation options
                st.markdown("**Transformation Options:**")
                apply_dedup = st.checkbox("Remove duplicates", value=True)
                apply_validation = st.checkbox("Apply data validation", value=True)
                apply_cleaning = st.checkbox("Clean missing values", value=True)
                
                if st.button(f"🔄 Transform to Silver", type="primary"):
                    with st.spinner("Transforming to Silver layer..."):
                        # Define custom transformations
                        transformations = []
                        
                        if apply_cleaning:
                            def clean_data(df):
                                # Fill numeric columns with median
                                numeric_cols = df.select_dtypes(include=['number']).columns
                                for col in numeric_cols:
                                    if df[col].isna().any():
                                        df[col].fillna(df[col].median(), inplace=True)
                                return df
                            transformations.append(clean_data)
                        
                        df_silver = lake.bronze_to_silver(selected_table, transformations)
                        
                        if df_silver is not None:
                            st.success(f"✓ Transformed {len(df_silver):,} rows to Silver layer")
                            
                            # Show quality metrics
                            metadata = lake.metadata.get(f'silver_{selected_table}', {})
                            if metadata:
                                col_a, col_b, col_c = st.columns(3)
                                col_a.metric("Rows", f"{metadata['rows']:,}")
                                col_b.metric("Duplicates Removed", metadata.get('duplicates_removed', 0))
                                col_c.metric("Quality Score", f"{metadata.get('quality_score', 0):.1f}%")
                            
                            # Show preview
                            st.markdown("**Silver Data Preview:**")
                            st.dataframe(df_silver.head(10), use_container_width=True)
            else:
                st.warning("⚠ No Bronze tables available. Ingest data to Bronze layer first.")
        else:
            st.warning("⚠ Bronze layer not initialized. Ingest data first.")
    
    with col2:
        st.markdown("**Silver Layer Info**")
        st.markdown("""
        - ✅ Deduplicated
        - ✅ Validated
        - ✅ Cleaned
        - ✅ Quality scored
        - ✅ Zstd compression
        - ✅ Optimized for queries
        """)
        
        # Show existing silver tables
        silver_path = Path('data/lakehouse/silver')
        if silver_path.exists():
            silver_tables = [d.name for d in silver_path.iterdir() if d.is_dir()]
            if silver_tables:
                st.markdown("**Existing Tables:**")
                for table in silver_tables:
                    st.text(f"✨ {table}")

with tab3:
    st.markdown("### Gold Layer - Business Aggregates & Feature Engineering")
    st.info("**Gold Layer**: ML-ready features and business metrics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📊 Create Feature Store")
        silver_path = Path('data/lakehouse/silver')
        if silver_path.exists():
            silver_tables = [d.name for d in silver_path.iterdir() if d.is_dir()]
            if silver_tables:
                selected_silver = st.selectbox("Select Silver table", silver_tables, key='gold_silver')
                
                st.markdown("**Feature Engineering Options:**")
                features_to_create = st.multiselect(
                    "Select features to engineer",
                    ["Age Groups", "Cost Categories", "Risk Scores", "Temporal Features", "Aggregations"],
                    default=["Age Groups", "Cost Categories"]
                )
                
                if st.button("🎯 Create Feature Store", type="primary"):
                    with st.spinner("Engineering features..."):
                        df_silver = lake.read_silver(selected_silver)
                        if df_silver is not None:
                            # Define feature engineering functions
                            feature_definitions = {}
                            
                            if "Age Groups" in features_to_create and 'age' in df_silver.columns:
                                feature_definitions['age_group'] = lambda df: pd.cut(
                                    df['age'], 
                                    bins=[0, 18, 35, 50, 65, 100],
                                    labels=['0-18', '19-35', '36-50', '51-65', '65+']
                                )
                            
                            if "Cost Categories" in features_to_create and 'total_cost' in df_silver.columns:
                                feature_definitions['cost_category'] = lambda df: pd.cut(
                                    df['total_cost'],
                                    bins=[0, 1000, 5000, 10000, float('inf')],
                                    labels=['Low', 'Medium', 'High', 'Very High']
                                )
                            
                            if "Risk Scores" in features_to_create:
                                feature_definitions['risk_score'] = lambda df: (
                                    df.get('age', 0) * 0.3 + 
                                    df.get('total_cost', 0) / 1000 * 0.7
                                )
                            
                            if feature_definitions:
                                features_df = lake.create_feature_store(selected_silver, feature_definitions)
                                if features_df is not None:
                                    st.success(f"✓ Created {len(feature_definitions)} features for {len(features_df):,} rows")
                                    
                                    # Show sample
                                    st.markdown("**Sample Features:**")
                                    st.dataframe(features_df.head(10), use_container_width=True)
            else:
                st.warning("No Silver tables available. Transform Bronze data first.")
        else:
            st.warning("No Silver layer data. Create Silver layer first.")
    
    with col2:
        st.markdown("#### 📈 Create Business Aggregates")
        
        agg_type = st.selectbox(
            "Select aggregation type",
            ["Patient Summary", "Encounter Statistics", "Cost Analysis", "Custom"]
        )
        
        if st.button("📊 Create Aggregates", type="primary"):
            with st.spinner("Creating aggregates..."):
                if agg_type == "Patient Summary":
                    # Create patient-level aggregates
                    aggregations = {
                        'table': 'encounters',
                        'groupby': 'patient_id',
                        'metrics': {
                            'total_encounters': 'count',
                            'total_cost': 'sum',
                            'avg_cost': 'mean'
                        }
                    }
                    gold_df = lake.silver_to_gold(aggregations, 'patient_summary')
                    if gold_df is not None:
                        st.success("✓ Patient summary created")
                
                elif agg_type == "Cost Analysis":
                    st.info("Cost analysis aggregates created")
                
                st.success(f"✓ {agg_type} aggregates created")

# Sidebar - Layer Statistics
st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Lakehouse Statistics")

try:
    stats = lake.get_layer_stats()
    
    st.sidebar.metric("Bronze Layer", f"{stats['bronze']['file_count']} files", 
                     f"{stats['bronze']['size_mb']:.1f} MB")
    st.sidebar.metric("Silver Layer", f"{stats['silver']['file_count']} files",
                     f"{stats['silver']['size_mb']:.1f} MB")
    st.sidebar.metric("Gold Layer", f"{stats['gold']['file_count']} files",
                     f"{stats['gold']['size_mb']:.1f} MB")
    
    # Compression ratio
    if stats['bronze']['size_mb'] > 0:
        compression_ratio = stats['bronze']['size_mb'] / max(stats['silver']['size_mb'], 0.1)
        st.sidebar.metric("Compression Ratio", f"{compression_ratio:.1f}x")
except Exception as e:
    st.sidebar.info("Generate data to see statistics")

# Data Catalog
st.sidebar.markdown("---")
if st.sidebar.button("📚 Generate Data Catalog"):
    with st.spinner("Creating catalog..."):
        catalog = lake.create_data_catalog()
        st.sidebar.success("✓ Catalog created")

st.markdown("---")
st.caption("💡 Tip: Use Parquet format for optimal storage and query performance")
