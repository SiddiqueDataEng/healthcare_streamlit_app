"""
Data Overview Page
Explore and understand the healthcare datasets
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent / 'src'))
from utils.helpers import get_missing_data_summary, create_summary_stats

st.set_page_config(page_title="Data Overview", page_icon="📊", layout="wide")

st.title("📊 Data Overview")
st.markdown("Explore and understand your healthcare datasets")

# Check if data is loaded
if not st.session_state.get('data_generated', False):
    st.warning("⚠ No data loaded. Please generate or load data from the home page.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    st.stop()

# Dataset selector
dataset_options = {
    'Patients': st.session_state.patients_df,
    'Encounters': st.session_state.encounters_df,
    'Conditions': st.session_state.conditions_df,
    'Medications': st.session_state.medications_df,
    'Observations': st.session_state.observations_df
}

selected_dataset = st.selectbox("Select Dataset", list(dataset_options.keys()))
df = dataset_options[selected_dataset]

# Tabs for different views
tab1, tab2, tab3, tab4 = st.tabs(["📋 Data Preview", "📊 Statistics", "🔍 Missing Data", "📈 Distributions"])

with tab1:
    st.markdown(f"### {selected_dataset} Data Preview")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Records", f"{len(df):,}")
    with col2:
        st.metric("Total Columns", len(df.columns))
    with col3:
        st.metric("Memory Usage", f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    st.markdown("---")
    
    # Search and filter
    col1, col2 = st.columns([3, 1])
    with col1:
        search_term = st.text_input("🔍 Search in data", "")
    with col2:
        n_rows = st.number_input("Rows to display", min_value=5, max_value=1000, value=100)
    
    # Apply search filter
    if search_term:
        mask = df.astype(str).apply(lambda x: x.str.contains(search_term, case=False, na=False)).any(axis=1)
        filtered_df = df[mask].head(n_rows)
        st.info(f"Found {mask.sum()} matching records")
    else:
        filtered_df = df.head(n_rows)
    
    st.dataframe(filtered_df, use_container_width=True, height=400)
    
    # Download button
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label=f"📥 Download {selected_dataset} CSV",
        data=csv,
        file_name=f"{selected_dataset.lower()}.csv",
        mime="text/csv"
    )

with tab2:
    st.markdown(f"### {selected_dataset} Statistics")
    
    # Column types
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Data Types")
        dtype_counts = df.dtypes.value_counts()
        fig = px.pie(
            values=dtype_counts.values,
            names=dtype_counts.index.astype(str),
            title="Column Data Types"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Column Information")
        col_info = pd.DataFrame({
            'Column': df.columns,
            'Type': df.dtypes.values,
            'Non-Null': df.count().values,
            'Null': df.isna().sum().values
        })
        st.dataframe(col_info, use_container_width=True, height=400)
    
    # Numeric statistics
    numeric_cols = df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        st.markdown("#### Numeric Column Statistics")
        summary_stats = create_summary_stats(df, numeric_cols)
        st.dataframe(summary_stats, use_container_width=True)

with tab3:
    st.markdown(f"### {selected_dataset} Missing Data Analysis")
    
    missing_summary = get_missing_data_summary(df)
    
    if len(missing_summary) == 0:
        st.success("✓ No missing data found in this dataset!")
    else:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Missing data bar chart
            fig = px.bar(
                missing_summary,
                x='Column',
                y='Missing %',
                color='Missing %',
                color_continuous_scale='Reds',
                title='Missing Data by Column'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### Missing Data Summary")
            st.dataframe(missing_summary, use_container_width=True, height=400)
        
        # Heatmap of missing data
        st.markdown("#### Missing Data Pattern")
        missing_matrix = df.isna().astype(int)
        
        if len(missing_matrix) > 100:
            missing_matrix = missing_matrix.sample(100)
        
        fig = px.imshow(
            missing_matrix.T,
            labels=dict(x="Record Index", y="Column", color="Missing"),
            color_continuous_scale=['#2ecc71', '#e74c3c'],
            aspect='auto'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.markdown(f"### {selected_dataset} Data Distributions")
    
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    if len(numeric_cols) > 0:
        st.markdown("#### Numeric Columns")
        
        selected_numeric = st.selectbox("Select numeric column", numeric_cols)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Histogram
            fig = px.histogram(
                df,
                x=selected_numeric,
                nbins=30,
                title=f'Distribution of {selected_numeric}'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Box plot
            fig = px.box(
                df,
                y=selected_numeric,
                title=f'Box Plot of {selected_numeric}'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    if len(categorical_cols) > 0:
        st.markdown("#### Categorical Columns")
        
        selected_categorical = st.selectbox("Select categorical column", categorical_cols)
        
        value_counts = df[selected_categorical].value_counts().head(20)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Bar chart
            fig = px.bar(
                x=value_counts.index,
                y=value_counts.values,
                labels={'x': selected_categorical, 'y': 'Count'},
                title=f'Top Values in {selected_categorical}'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Pie chart
            fig = px.pie(
                values=value_counts.values,
                names=value_counts.index,
                title=f'Distribution of {selected_categorical}'
            )
            st.plotly_chart(fig, use_container_width=True)

# Footer
st.markdown("---")
st.caption("💡 Tip: Use the tabs above to explore different aspects of your data")
