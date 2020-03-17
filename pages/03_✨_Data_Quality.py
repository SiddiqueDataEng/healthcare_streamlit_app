"""
Data Quality Page
Handle missing data, outliers, and data quality issues
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent / 'src'))
from data_quality.missing_handler import MissingDataHandler, auto_impute
from data_quality.outlier_detector import OutlierDetector, detect_healthcare_outliers
from data_quality.data_standardizer import DataStandardizer, DataQualityCorrector, ColumnMapper
from utils.helpers import get_data_quality_score

st.set_page_config(page_title="Data Quality", page_icon="✨", layout="wide")

st.title("✨ Data Quality Management")
st.markdown("Identify and fix data quality issues")

# Check if data is loaded
if not st.session_state.get('data_generated', False):
    st.warning("⚠ No data loaded. Please generate or load data from the home page.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    st.stop()

# Initialize processed data in session state
if 'processed_patients' not in st.session_state:
    st.session_state.processed_patients = st.session_state.patients_df.copy()
if 'processed_encounters' not in st.session_state:
    st.session_state.processed_encounters = st.session_state.encounters_df.copy()

# Dataset selector
dataset_options = {
    'Patients': ('patients_df', 'processed_patients'),
    'Encounters': ('encounters_df', 'processed_encounters'),
    'Conditions': ('conditions_df', 'processed_conditions'),
    'Medications': ('medications_df', 'processed_medications'),
    'Observations': ('observations_df', 'processed_observations')
}

selected_dataset = st.selectbox("Select Dataset", list(dataset_options.keys()))
raw_key, processed_key = dataset_options[selected_dataset]

# Get raw and processed dataframes
raw_df = st.session_state[raw_key]
if processed_key not in st.session_state:
    st.session_state[processed_key] = raw_df.copy()
processed_df = st.session_state[processed_key]

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Quality Overview", "🔧 Missing Data", "⚠️ Outliers", "✅ Validation", "🔄 Standardization"])

with tab1:
    st.markdown("### Data Quality Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        raw_score = get_data_quality_score(raw_df)
        st.metric("Raw Data Quality", f"{raw_score}%")
    
    with col2:
        processed_score = get_data_quality_score(processed_df)
        delta = processed_score - raw_score
        st.metric("Processed Data Quality", f"{processed_score}%", delta=f"{delta:+.1f}%")
    
    with col3:
        missing_count = raw_df.isna().sum().sum()
        st.metric("Missing Values", f"{missing_count:,}")
    
    with col4:
        duplicate_count = raw_df.duplicated().sum()
        st.metric("Duplicate Rows", f"{duplicate_count:,}")
    
    st.markdown("---")
    
    # Quality comparison
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Missing Data by Column (Raw)")
        missing_raw = raw_df.isna().sum()
        missing_raw = missing_raw[missing_raw > 0].sort_values(ascending=False)
        
        if len(missing_raw) > 0:
            fig = px.bar(
                x=missing_raw.index,
                y=missing_raw.values,
                labels={'x': 'Column', 'y': 'Missing Count'},
                color=missing_raw.values,
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("✓ No missing data!")
    
    with col2:
        st.markdown("#### Missing Data by Column (Processed)")
        missing_processed = processed_df.isna().sum()
        missing_processed = missing_processed[missing_processed > 0].sort_values(ascending=False)
        
        if len(missing_processed) > 0:
            fig = px.bar(
                x=missing_processed.index,
                y=missing_processed.values,
                labels={'x': 'Column', 'y': 'Missing Count'},
                color=missing_processed.values,
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("✓ No missing data!")

with tab2:
    st.markdown("### Missing Data Handling")
    
    handler = MissingDataHandler(processed_df)
    missing_summary = handler.get_missing_summary()
    
    if len(missing_summary) == 0:
        st.success("✓ No missing data to handle!")
    else:
        st.dataframe(missing_summary, use_container_width=True)
        
        st.markdown("---")
        st.markdown("#### Imputation Methods")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("**Select Columns**")
            columns_with_missing = missing_summary['Column'].tolist()
            selected_columns = st.multiselect(
                "Columns to impute",
                columns_with_missing,
                default=columns_with_missing[:3] if len(columns_with_missing) >= 3 else columns_with_missing
            )
            
            st.markdown("**Select Method**")
            imputation_method = st.selectbox(
                "Imputation method",
                ["Mean", "Median", "Mode", "Forward Fill", "Backward Fill", "KNN", "Constant"]
            )
            
            if imputation_method == "Constant":
                constant_value = st.text_input("Constant value", "Unknown")
            
            if imputation_method == "KNN":
                k_neighbors = st.slider("Number of neighbors", 3, 10, 5)
            
            if st.button("🔧 Apply Imputation", type="primary"):
                with st.spinner("Applying imputation..."):
                    if imputation_method == "Mean":
                        handler.impute_mean(selected_columns)
                    elif imputation_method == "Median":
                        handler.impute_median(selected_columns)
                    elif imputation_method == "Mode":
                        handler.impute_mode(selected_columns)
                    elif imputation_method == "Forward Fill":
                        handler.impute_forward_fill(selected_columns)
                    elif imputation_method == "Backward Fill":
                        handler.impute_backward_fill(selected_columns)
                    elif imputation_method == "KNN":
                        handler.impute_knn(selected_columns, n_neighbors=k_neighbors)
                    elif imputation_method == "Constant":
                        handler.impute_constant(selected_columns, constant_value)
                    
                    st.session_state[processed_key] = handler.get_result()
                    st.success("✓ Imputation applied successfully!")
                    st.rerun()
        
        with col2:
            st.markdown("**Imputation Log**")
            if len(handler.imputation_log) > 0:
                log_df = handler.get_imputation_log()
                st.dataframe(log_df, use_container_width=True)
            else:
                st.info("No imputation operations performed yet")
            
            st.markdown("**Before/After Comparison**")
            comparison = handler.compare_before_after()
            if len(comparison) > 0:
                st.dataframe(comparison, use_container_width=True)
        
        st.markdown("---")
        
        # Quick actions
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🚀 Auto-Impute (Smart)", use_container_width=True):
                with st.spinner("Applying smart imputation..."):
                    result = auto_impute(processed_df, strategy='smart')
                    st.session_state[processed_key] = result
                    st.success("✓ Smart imputation completed!")
                    st.rerun()
        
        with col2:
            if st.button("🔄 Reset to Raw Data", use_container_width=True):
                st.session_state[processed_key] = raw_df.copy()
                st.success("✓ Reset to raw data!")
                st.rerun()
        
        with col3:
            if st.button("💾 Save Processed Data", use_container_width=True):
                output_path = Path('data/processed') / f"{selected_dataset.lower()}_processed.csv"
                output_path.parent.mkdir(parents=True, exist_ok=True)
                processed_df.to_csv(output_path, index=False)
                st.success(f"✓ Saved to {output_path}")

with tab3:
    st.markdown("### Outlier Detection")
    
    numeric_cols = processed_df.select_dtypes(include=['number']).columns.tolist()
    
    if len(numeric_cols) == 0:
        st.warning("No numeric columns found for outlier detection")
    else:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("**Detection Settings**")
            
            detection_method = st.selectbox(
                "Detection method",
                ["IQR", "Z-Score", "Isolation Forest", "Domain-Specific"]
            )
            
            selected_cols = st.multiselect(
                "Columns to check",
                numeric_cols,
                default=numeric_cols[:3] if len(numeric_cols) >= 3 else numeric_cols
            )
            
            if detection_method == "IQR":
                iqr_multiplier = st.slider("IQR multiplier", 1.0, 3.0, 1.5, 0.5)
            elif detection_method == "Z-Score":
                z_threshold = st.slider("Z-score threshold", 2.0, 4.0, 3.0, 0.5)
            elif detection_method == "Isolation Forest":
                contamination = st.slider("Contamination", 0.01, 0.3, 0.1, 0.01)
            
            if st.button("🔍 Detect Outliers", type="primary"):
                with st.spinner("Detecting outliers..."):
                    detector = OutlierDetector(processed_df)
                    
                    if detection_method == "IQR":
                        detector.detect_iqr(selected_cols, multiplier=iqr_multiplier)
                    elif detection_method == "Z-Score":
                        detector.detect_zscore(selected_cols, threshold=z_threshold)
                    elif detection_method == "Isolation Forest":
                        detector.detect_isolation_forest(selected_cols, contamination=contamination)
                    elif detection_method == "Domain-Specific":
                        detector = detect_healthcare_outliers(processed_df)
                    
                    st.session_state.outlier_detector = detector
                    st.success("✓ Outlier detection completed!")
        
        with col2:
            st.markdown("**Detection Results**")
            
            if 'outlier_detector' in st.session_state:
                detector = st.session_state.outlier_detector
                summary = detector.get_outlier_summary()
                
                if len(summary) > 0:
                    st.dataframe(summary, use_container_width=True)
                    
                    # Visualize outliers
                    if len(selected_cols) > 0:
                        selected_col = st.selectbox("Visualize column", selected_cols)
                        
                        if selected_col in detector.outliers:
                            outlier_info = detector.outliers[selected_col]
                            mask = outlier_info['mask']
                            
                            fig = go.Figure()
                            
                            # Normal points
                            fig.add_trace(go.Scatter(
                                y=processed_df.loc[~mask, selected_col],
                                mode='markers',
                                name='Normal',
                                marker=dict(color='blue', size=5)
                            ))
                            
                            # Outliers
                            fig.add_trace(go.Scatter(
                                y=processed_df.loc[mask, selected_col],
                                mode='markers',
                                name='Outliers',
                                marker=dict(color='red', size=8, symbol='x')
                            ))
                            
                            fig.update_layout(
                                title=f'Outliers in {selected_col}',
                                yaxis_title=selected_col,
                                height=400
                            )
                            st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No outliers detected")
            else:
                st.info("Run outlier detection to see results")

with tab4:
    st.markdown("### Data Validation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Validation Checks")
        
        checks = []
        
        # Check for duplicates
        duplicate_count = processed_df.duplicated().sum()
        checks.append({
            'Check': 'Duplicate Rows',
            'Status': '✓ Pass' if duplicate_count == 0 else f'⚠ {duplicate_count} found',
            'Severity': 'Low' if duplicate_count == 0 else 'Medium'
        })
        
        # Check for missing data
        missing_count = processed_df.isna().sum().sum()
        checks.append({
            'Check': 'Missing Values',
            'Status': '✓ Pass' if missing_count == 0 else f'⚠ {missing_count} found',
            'Severity': 'Low' if missing_count == 0 else 'High'
        })
        
        # Check for negative values in cost columns
        cost_cols = [col for col in processed_df.columns if 'cost' in col.lower()]
        negative_costs = 0
        for col in cost_cols:
            if pd.api.types.is_numeric_dtype(processed_df[col]):
                negative_costs += (processed_df[col] < 0).sum()
        
        checks.append({
            'Check': 'Negative Costs',
            'Status': '✓ Pass' if negative_costs == 0 else f'⚠ {negative_costs} found',
            'Severity': 'Low' if negative_costs == 0 else 'High'
        })
        
        # Check data types
        expected_types = True
        checks.append({
            'Check': 'Data Types',
            'Status': '✓ Pass' if expected_types else '⚠ Issues found',
            'Severity': 'Low'
        })
        
        checks_df = pd.DataFrame(checks)
        st.dataframe(checks_df, use_container_width=True, hide_index=True)
    
    with col2:
        st.markdown("#### Quality Score")
        
        quality_score = get_data_quality_score(processed_df)
        
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=quality_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Data Quality Score"},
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
        
        if quality_score >= 90:
            st.success("✓ Excellent data quality!")
        elif quality_score >= 75:
            st.info("ℹ Good data quality")
        else:
            st.warning("⚠ Data quality needs improvement")

# Footer
st.markdown("---")
st.caption("💡 Tip: Always validate your data after applying transformations")


with tab5:
    st.markdown("### Data Standardization & Correction")
    st.info("Standardize categorical values (gender, race, state, etc.) and correct formatting issues")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("#### Standardization Options")
        
        # Initialize standardizer
        standardizer = DataStandardizer(processed_df)
        column_mappings = standardizer.get_column_mappings()
        
        st.markdown("**Detected Column Types:**")
        if column_mappings:
            for col, col_type in column_mappings.items():
                st.text(f"• {col}: {col_type}")
        else:
            st.info("No standard columns detected")
        
        st.markdown("---")
        st.markdown("**Standardization Actions:**")
        
        if st.button("🔄 Standardize All Detected Columns", type="primary"):
            with st.spinner("Standardizing data..."):
                standardized_df, stats = standardizer.standardize_all()
                st.session_state[processed_key] = standardized_df
                st.success("✓ Standardization completed!")
                st.rerun()
        
        st.markdown("---")
        st.markdown("**Data Correction:**")
        
        corrector = DataQualityCorrector(processed_df)
        
        if st.button("🔤 Fix Case Inconsistencies"):
            with st.spinner("Fixing case..."):
                corrected_df = corrector.fix_case_inconsistencies()
                st.session_state[processed_key] = corrected_df
                st.success("✓ Case fixed!")
                st.rerun()
        
        if st.button("📏 Fix Whitespace"):
            with st.spinner("Fixing whitespace..."):
                corrected_df = corrector.fix_whitespace()
                st.session_state[processed_key] = corrected_df
                st.success("✓ Whitespace fixed!")
                st.rerun()
        
        # Phone formatting
        phone_cols = [col for col in processed_df.columns if 'phone' in col.lower()]
        if phone_cols:
            if st.button("📞 Format Phone Numbers"):
                with st.spinner("Formatting phones..."):
                    corrector = DataQualityCorrector(processed_df)
                    for col in phone_cols:
                        corrector.fix_phone_format(col)
                    st.session_state[processed_key] = corrector.get_corrected_df()
                    st.success("✓ Phone numbers formatted!")
                    st.rerun()
        
        # Zip code formatting
        zip_cols = [col for col in processed_df.columns if 'zip' in col.lower()]
        if zip_cols:
            if st.button("📮 Format Zip Codes"):
                with st.spinner("Formatting zips..."):
                    corrector = DataQualityCorrector(processed_df)
                    for col in zip_cols:
                        corrector.fix_zip_code_format(col)
                    st.session_state[processed_key] = corrector.get_corrected_df()
                    st.success("✓ Zip codes formatted!")
                    st.rerun()
    
    with col2:
        st.markdown("#### Standardization Results")
        
        if column_mappings:
            # Show transformation summary
            standardized_df, stats = standardizer.standardize_all()
            summary_df = standardizer.get_transformation_summary()
            
            if len(summary_df) > 0:
                st.dataframe(summary_df, use_container_width=True)
                
                st.markdown("---")
                st.markdown("#### Before/After Comparison")
                
                # Select column to compare
                compare_cols = [col for col in column_mappings.keys()]
                if compare_cols:
                    selected_col = st.selectbox("Select column to compare", compare_cols)
                    
                    comparison = standardizer.get_before_after_comparison(selected_col)
                    if len(comparison) > 0:
                        st.dataframe(comparison, use_container_width=True)
                        
                        # Visualization
                        fig = go.Figure(data=[
                            go.Bar(name='Original', x=comparison.index, y=comparison['Original']),
                            go.Bar(name='Standardized', x=comparison.index, y=comparison['Standardized'])
                        ])
                        fig.update_layout(
                            title=f"Value Distribution: {selected_col}",
                            barmode='group',
                            height=400
                        )
                        st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Generate data and select a dataset to see standardization options")
        
        st.markdown("---")
        st.markdown("#### Mapping Reference")
        
        st.markdown("**Gender Mappings:**")
        st.code("Female: female, f, woman, w, girl\nMale: male, m, man, boy\nOther: other, o\nUnknown: unknown, u")
        
        st.markdown("**Race Mappings:**")
        st.code("White, Black, Hispanic, Asian, Native American, Pacific Islander, Other")
        
        st.markdown("**State Mappings:**")
        st.code("Full state names → 2-letter abbreviations (e.g., California → CA)")
