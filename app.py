"""
Healthcare Data Analytics Platform - Enhanced Main Dashboard
A comprehensive end-to-end healthcare data analysis platform with all features integrated
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys
from datetime import datetime

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from utils.data_generator import HealthcareDataGenerator
from utils.helpers import get_data_quality_score, format_currency, format_percentage

# Try to import glossary functions, use fallbacks if not available
try:
    from utils.glossary import get_tooltip, search_glossary
except ImportError:
    # Fallback functions if glossary not available
    def get_tooltip(term, glossary_type="technical", detail_level="simple"):
        return f"Information about {term}"
    
    def search_glossary(search_term, glossary_type=None):
        return []

# Page configuration
st.set_page_config(
    page_title="Healthcare Analytics Platform",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Enhanced Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3.5rem;
        font-weight: bold;
        background: linear-gradient(120deg, #1f77b4, #2ca02c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.3rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: white;
    }
    .feature-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.8rem;
        border-left: 4px solid #1f77b4;
        margin-bottom: 1rem;
        transition: transform 0.2s;
    }
    .feature-card:hover {
        transform: translateX(5px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    .status-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 1rem;
        font-size: 0.85rem;
        font-weight: bold;
    }
    .status-success {
        background-color: #d4edda;
        color: #155724;
    }
    .status-warning {
        background-color: #fff3cd;
        color: #856404;
    }
    .status-info {
        background-color: #d1ecf1;
        color: #0c5460;
    }
    .quick-action-btn {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        cursor: pointer;
        transition: transform 0.2s;
    }
    .quick-action-btn:hover {
        transform: scale(1.05);
    }
    .stButton>button {
        width: 100%;
        border-radius: 0.5rem;
        font-weight: 500;
    }
    .tooltip {
        position: relative;
        display: inline-block;
        border-bottom: 1px dotted #666;
        cursor: help;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
if 'data_generated' not in st.session_state:
    st.session_state.data_generated = False
if 'patients_df' not in st.session_state:
    st.session_state.patients_df = None
if 'encounters_df' not in st.session_state:
    st.session_state.encounters_df = None
if 'conditions_df' not in st.session_state:
    st.session_state.conditions_df = None
if 'medications_df' not in st.session_state:
    st.session_state.medications_df = None
if 'observations_df' not in st.session_state:
    st.session_state.observations_df = None
if 'last_generated' not in st.session_state:
    st.session_state.last_generated = None


def load_or_generate_data():
    """Load existing data or generate new data"""
    data_dir = Path('data/raw')
    
    if (data_dir / 'patients.csv').exists():
        try:
            st.session_state.patients_df = pd.read_csv(data_dir / 'patients.csv')
            st.session_state.encounters_df = pd.read_csv(data_dir / 'encounters.csv')
            st.session_state.conditions_df = pd.read_csv(data_dir / 'conditions.csv')
            st.session_state.medications_df = pd.read_csv(data_dir / 'medications.csv')
            st.session_state.observations_df = pd.read_csv(data_dir / 'observations.csv')
            st.session_state.data_generated = True
            return True
        except Exception as e:
            st.error(f"Error loading data: {e}")
            return False
    
    return False


def generate_new_data(n_patients=1000):
    """Generate new synthetic data"""
    with st.spinner('🔄 Generating synthetic healthcare data...'):
        generator = HealthcareDataGenerator(n_patients=n_patients)
        generator.generate_all()
        generator.save_to_csv()
        
        st.session_state.patients_df = generator.patients_df
        st.session_state.encounters_df = generator.encounters_df
        st.session_state.conditions_df = generator.conditions_df
        st.session_state.medications_df = generator.medications_df
        st.session_state.observations_df = generator.observations_df
        st.session_state.data_generated = True
        st.session_state.last_generated = datetime.now()
        
        st.success(f'✓ Generated data for {n_patients:,} patients!')


def render_sidebar():
    """Enhanced sidebar with all features"""
    with st.sidebar:
        # Logo and branding
        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <h1 style='color: #1f77b4; margin: 0;'>🏥</h1>
            <h3 style='margin: 0.5rem 0;'>Healthcare Analytics</h3>
            <p style='color: #666; font-size: 0.9rem;'>Enterprise Data Platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Data Management Section
        st.markdown("### 📊 Data Management")
        
        # Data generation
        with st.expander("🔄 Generate Data", expanded=not st.session_state.data_generated):
            n_patients = st.number_input(
                "Number of Patients", 
                min_value=100, 
                value=1000, 
                step=100,
                help=get_tooltip("Data Quality", "technical", "simple")
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🎲 Generate", type="primary", use_container_width=True):
                    generate_new_data(n_patients)
                    st.rerun()
            
            with col2:
                if st.button("📂 Load", use_container_width=True):
                    if load_or_generate_data():
                        st.success("✓ Loaded!")
                        st.rerun()
                    else:
                        st.warning("No data found")
        
        # Data Status
        if st.session_state.data_generated:
            st.markdown("### ✅ Data Status")
            st.success("Data Ready")
            
            # Metrics
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Patients", f"{len(st.session_state.patients_df):,}")
            with col2:
                st.metric("Encounters", f"{len(st.session_state.encounters_df):,}")
            
            # Last generated
            if st.session_state.last_generated:
                st.caption(f"Generated: {st.session_state.last_generated.strftime('%Y-%m-%d %H:%M')}")
            
            # Quality score
            quality_score = get_data_quality_score(st.session_state.patients_df)
            st.progress(quality_score / 100)
            st.caption(f"Data Quality: {quality_score:.1f}%")
        else:
            st.markdown("### ⚠️ No Data")
            st.info("Generate or load data to begin")
        
        st.markdown("---")
        
        # Quick Navigation
        st.markdown("### 🚀 Quick Access")
        
        pages = {
            "📊 Data Overview": "pages/01_📊_Data_Overview.py",
            "🔧 ETL Pipeline": "pages/02_🔧_ETL_Pipeline.py",
            "✨ Data Quality": "pages/03_✨_Data_Quality.py",
            "🔄 Transformation": "pages/04_Transformation.py",
            "📈 Analytics": "pages/05_📈_Analytics.py",
            "🤖 ML Models": "pages/06_🤖_ML_Models.py",
            "🔍 SQL Analytics": "pages/07_🔍_SQL_Analytics.py",
            "💰 Medical Billing": "pages/08_💰_Medical_Billing.py"
        }
        
        for page_name, page_path in pages.items():
            if st.button(page_name, use_container_width=True):
                st.switch_page(page_path)
        
        st.markdown("---")
        
        # Help & Resources
        with st.expander("❓ Help & Resources"):
            st.markdown("""
            **Documentation:**
            - 🚀 START_HERE.txt
            - 📖 README.md
            - 🎯 User Guide
            
            **Quick Tips:**
            - Generate data first
            - Check data quality
            - Explore analytics
            - Train ML models
            """)
        
        # Footer
        st.markdown("---")
        st.caption("v2.0 | Enterprise Edition")
        st.caption("Built with ❤️ for Healthcare")


def render_welcome_screen():
    """Enhanced welcome screen for new users"""
    st.markdown('<div class="main-header">🏥 Healthcare Data Analytics Platform</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Enterprise-Grade Data Engineering, Quality, Analytics & Machine Learning</div>', unsafe_allow_html=True)
    
    # Feature highlights
    st.markdown("## 🌟 Platform Capabilities")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>📊 Data Engineering</h3>
            <ul>
                <li>Synthetic data generation</li>
                <li>ETL pipelines with logging</li>
                <li>Medallion architecture (Bronze/Silver/Gold)</li>
                <li>Parquet format with compression</li>
                <li>Data lineage tracking</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>✨ Data Quality</h3>
            <ul>
                <li>8+ imputation methods</li>
                <li>4 outlier detection methods</li>
                <li>Automatic standardization</li>
                <li>Column mapping</li>
                <li>Data validation</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <h3>🤖 Analytics & ML</h3>
            <ul>
                <li>50+ visualizations</li>
                <li>SQL analytics</li>
                <li>Ensemble ML models</li>
                <li>Feature engineering</li>
                <li>Predictive analytics</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Getting started
    st.markdown("## 🚀 Get Started in 3 Steps")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### Step 1: Generate Data
        Use the sidebar to generate synthetic healthcare data
        
        **Options:**
        - Choose number of patients
        - Automatic quality issues
        - 5 healthcare datasets
        """)
    
    with col2:
        st.markdown("""
        ### Step 2: Explore Features
        Navigate through 7 interactive pages
        
        **Pages:**
        - Data Overview
        - ETL Pipeline
        - Data Quality
        - Transformation
        - Analytics
        - ML Models
        - SQL Analytics
        """)
    
    with col3:
        st.markdown("""
        ### Step 3: Analyze & Model
        Use advanced analytics and ML
        
        **Capabilities:**
        - Interactive dashboards
        - Custom SQL queries
        - Predictive models
        - Export results
        """)
    
    st.markdown("---")
    
    # Quick actions
    st.markdown("## ⚡ Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📚 View Documentation", use_container_width=True):
            st.info("Check README.md and other .md files in the project folder")
    
    with col2:
        if st.button("🎓 Tutorial", use_container_width=True):
            st.info("See 🎯_COMPLETE_USER_GUIDE.md for detailed workflows")
    
    with col3:
        if st.button("🔍 Search Glossary", use_container_width=True):
            st.session_state.show_glossary = True
            st.rerun()
    
    with col4:
        if st.button("📊 Sample Dashboard", use_container_width=True):
            st.info("Generate data first to see the dashboard")
    
    # Glossary search
    if st.session_state.get('show_glossary', False):
        st.markdown("---")
        st.markdown("### 🔍 Glossary Search")
        
        search_term = st.text_input("Search for a term", placeholder="e.g., ETL, Standardization, Medallion")
        
        if search_term:
            results = search_glossary(search_term)
            
            if results:
                for result in results:
                    with st.expander(f"**{result['term']}** ({result['type']})"):
                        st.markdown(f"**Simple:** {result['simple']}")
                        st.markdown(f"**Detailed:** {result['detailed']}")
                        st.markdown(f"**Example:** {result['example']}")
            else:
                st.warning("No results found")


def render_dashboard():
    """Enhanced main dashboard with all features"""
    st.markdown('<div class="main-header">🏥 Healthcare Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Real-time insights from your healthcare data</div>', unsafe_allow_html=True)
    
    # Key Performance Indicators
    st.markdown("## 📊 Key Performance Indicators")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        total_patients = len(st.session_state.patients_df)
        st.metric(
            label="Total Patients",
            value=f"{total_patients:,}",
            delta=None,
            help=get_tooltip("Population Health", "medical", "simple")
        )
    
    with col2:
        total_encounters = len(st.session_state.encounters_df)
        avg_encounters = total_encounters / total_patients
        st.metric(
            label="Total Encounters",
            value=f"{total_encounters:,}",
            delta=f"{avg_encounters:.1f} avg/patient",
            help=get_tooltip("Encounter", "medical", "simple")
        )
    
    with col3:
        if 'total_cost' in st.session_state.encounters_df.columns:
            total_cost = st.session_state.encounters_df['total_cost'].sum()
            avg_cost = total_cost / total_encounters
            st.metric(
                label="Total Healthcare Cost",
                value=format_currency(total_cost),
                delta=f"{format_currency(avg_cost)} avg",
                help="Total cost across all encounters"
            )
    
    with col4:
        quality_score = get_data_quality_score(st.session_state.patients_df)
        st.metric(
            label="Data Quality Score",
            value=f"{quality_score:.1f}%",
            delta="Good" if quality_score >= 80 else "Needs Improvement",
            help=get_tooltip("Data Quality", "technical", "simple")
        )
    
    with col5:
        total_conditions = len(st.session_state.conditions_df)
        st.metric(
            label="Total Conditions",
            value=f"{total_conditions:,}",
            delta=f"{total_conditions/total_patients:.1f} avg/patient",
            help=get_tooltip("Condition", "medical", "simple")
        )
    
    st.markdown("---")
    
    # Data Quality Overview
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📋 Data Quality by Dataset")
        
        datasets = {
            'Patients': st.session_state.patients_df,
            'Encounters': st.session_state.encounters_df,
            'Conditions': st.session_state.conditions_df,
            'Medications': st.session_state.medications_df,
            'Observations': st.session_state.observations_df
        }
        
        quality_data = []
        for name, df in datasets.items():
            score = get_data_quality_score(df)
            missing = df.isna().sum().sum()
            quality_data.append({
                'Dataset': name,
                'Quality Score': score,
                'Missing Values': missing,
                'Rows': len(df)
            })
        
        quality_df = pd.DataFrame(quality_data)
        
        fig = px.bar(
            quality_df,
            x='Dataset',
            y='Quality Score',
            color='Quality Score',
            color_continuous_scale='RdYlGn',
            range_color=[0, 100],
            text='Quality Score',
            hover_data=['Missing Values', 'Rows']
        )
        fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 🎯 Data Status")
        
        for _, row in quality_df.iterrows():
            score = row['Quality Score']
            if score >= 90:
                badge_class = "status-success"
                icon = "✅"
            elif score >= 75:
                badge_class = "status-info"
                icon = "ℹ️"
            else:
                badge_class = "status-warning"
                icon = "⚠️"
            
            st.markdown(f"""
            <div style='margin-bottom: 1rem;'>
                <strong>{row['Dataset']}</strong><br>
                <span class='status-badge {badge_class}'>{icon} {score:.1f}%</span><br>
                <small>{row['Rows']:,} rows | {row['Missing Values']} missing</small>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")

    
    # Patient Demographics & Clinical Insights
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 👥 Patient Demographics")
        
        if 'age' in st.session_state.patients_df.columns:
            age_data = st.session_state.patients_df['age'].dropna()
            
            fig = go.Figure()
            fig.add_trace(go.Histogram(
                x=age_data,
                nbinsx=20,
                marker_color='#1f77b4',
                name='Age Distribution',
                hovertemplate='Age: %{x}<br>Count: %{y}<extra></extra>'
            ))
            fig.update_layout(
                xaxis_title='Age',
                yaxis_title='Count',
                height=350,
                showlegend=False,
                hovermode='x'
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Age statistics
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Avg Age", f"{age_data.mean():.1f}")
            col_b.metric("Median Age", f"{age_data.median():.1f}")
            col_c.metric("Age Range", f"{age_data.min():.0f}-{age_data.max():.0f}")
    
    with col2:
        st.markdown("### 🏥 Encounter Distribution")
        
        if 'encounter_class' in st.session_state.encounters_df.columns:
            encounter_counts = st.session_state.encounters_df['encounter_class'].value_counts()
            
            fig = px.pie(
                values=encounter_counts.values,
                names=encounter_counts.index,
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig.update_traces(
                textposition='inside',
                textinfo='percent+label',
                hovertemplate='%{label}<br>Count: %{value}<br>Percent: %{percent}<extra></extra>'
            )
            fig.update_layout(height=350, showlegend=True)
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Cost Analysis & Trends
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 💰 Cost Analysis")
        
        if 'total_cost' in st.session_state.encounters_df.columns:
            cost_data = st.session_state.encounters_df['total_cost'].dropna()
            
            fig = go.Figure()
            fig.add_trace(go.Box(
                y=cost_data,
                name='Cost Distribution',
                marker_color='#2ca02c',
                boxmean='sd'
            ))
            fig.update_layout(
                yaxis_title='Cost ($)',
                height=350,
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Cost statistics
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Avg Cost", format_currency(cost_data.mean()))
            col_b.metric("Median Cost", format_currency(cost_data.median()))
            col_c.metric("Total Cost", format_currency(cost_data.sum()))
    
    with col2:
        st.markdown("### 📊 Top Conditions")
        
        if 'condition_description' in st.session_state.conditions_df.columns:
            top_conditions = st.session_state.conditions_df['condition_description'].value_counts().head(10)
            
            fig = px.bar(
                x=top_conditions.values,
                y=top_conditions.index,
                orientation='h',
                color=top_conditions.values,
                color_continuous_scale='Blues'
            )
            fig.update_layout(
                xaxis_title='Count',
                yaxis_title='',
                height=350,
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Missing Data Handling Section
    st.markdown("## 🔧 Quick Data Quality Actions")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📋 Missing Data Summary")
        
        # Calculate missing data for all datasets
        missing_summary = []
        for name, df in datasets.items():
            total_cells = df.shape[0] * df.shape[1]
            missing_cells = df.isna().sum().sum()
            missing_pct = (missing_cells / total_cells * 100) if total_cells > 0 else 0
            
            missing_summary.append({
                'Dataset': name,
                'Total Cells': total_cells,
                'Missing Cells': missing_cells,
                'Missing %': missing_pct,
                'Rows': len(df),
                'Columns': len(df.columns)
            })
        
        missing_df = pd.DataFrame(missing_summary)
        
        # Visualize missing data
        fig = px.bar(
            missing_df,
            x='Dataset',
            y='Missing %',
            color='Missing %',
            color_continuous_scale='Reds',
            text='Missing %'
        )
        fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### ⚡ Quick Actions")
        
        st.markdown("**Imputation Methods:**")
        
        if st.button("🔢 Mean Imputation", use_container_width=True, key="mean_imp", help="Fill missing numeric values with column mean"):
            st.info("Go to Data Quality page for detailed imputation")
        
        if st.button("📊 Median Imputation", use_container_width=True, key="median_imp", help="Fill missing numeric values with column median"):
            st.info("Go to Data Quality page for detailed imputation")
        
        if st.button("🎯 Mode Imputation", use_container_width=True, key="mode_imp", help="Fill missing categorical values with most common value"):
            st.info("Go to Data Quality page for detailed imputation")
        
        if st.button("🤖 KNN Imputation", use_container_width=True, key="knn_imp", help="Use K-Nearest Neighbors to estimate missing values"):
            st.info("Go to Data Quality page for advanced imputation")
        
        if st.button("🔬 MICE Imputation", use_container_width=True, key="mice_imp", help="Multiple Imputation by Chained Equations"):
            st.info("Go to Data Quality page for advanced imputation")
        
        st.markdown("---")
        
        if st.button("✨ Go to Data Quality Page", type="primary", use_container_width=True, key="goto_quality"):
            st.switch_page("pages/03_✨_Data_Quality.py")
    
    # Missing data details table
    st.markdown("#### 📊 Missing Data Details")
    st.dataframe(
        missing_df.style.background_gradient(subset=['Missing %'], cmap='Reds'),
        use_container_width=True,
        hide_index=True
    )
    
    st.markdown("---")
    
    # Recent Activity & Quick Actions
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📅 Recent Activity")
        
        if 'start_date' in st.session_state.encounters_df.columns:
            recent_encounters = st.session_state.encounters_df.sort_values('start_date', ascending=False).head(10)
            display_cols = ['encounter_id', 'patient_id', 'start_date', 'encounter_class', 'total_cost']
            display_cols = [col for col in display_cols if col in recent_encounters.columns]
            
            st.dataframe(
                recent_encounters[display_cols].style.format({
                    'total_cost': lambda x: format_currency(x) if pd.notna(x) else 'N/A'
                }),
                use_container_width=True,
                hide_index=True
            )
    
    with col2:
        st.markdown("### 🚀 Quick Actions")
        
        if st.button("📊 View Full Data", use_container_width=True):
            st.switch_page("pages/01_📊_Data_Overview.py")
        
        if st.button("✨ Check Quality", use_container_width=True):
            st.switch_page("pages/03_✨_Data_Quality.py")
        
        if st.button("🔄 Transform Data", use_container_width=True):
            st.switch_page("pages/04_Transformation.py")
        
        if st.button("📈 View Analytics", use_container_width=True):
            st.switch_page("pages/05_📈_Analytics.py")
        
        if st.button("🤖 Train Models", use_container_width=True):
            st.switch_page("pages/06_🤖_ML_Models.py")
        
        if st.button("🔍 SQL Queries", use_container_width=True):
            st.switch_page("pages/07_🔍_SQL_Analytics.py")
        
        if st.button("💰 Medical Billing", use_container_width=True):
            st.switch_page("pages/08_💰_Medical_Billing.py")
    
    st.markdown("---")
    
    # System Information
    with st.expander("ℹ️ System Information"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**Platform Version**")
            st.text("v2.0 Enterprise")
            st.text("200+ Features")
            st.text("7 Interactive Pages")
        
        with col2:
            st.markdown("**Data Status**")
            st.text(f"Patients: {len(st.session_state.patients_df):,}")
            st.text(f"Encounters: {len(st.session_state.encounters_df):,}")
            st.text(f"Quality: {quality_score:.1f}%")
        
        with col3:
            st.markdown("**Capabilities**")
            st.text("✓ Medallion Architecture")
            st.text("✓ Data Standardization")
            st.text("✓ ML Ensemble Models")


def main():
    """Main application entry point"""
    
    # Render enhanced sidebar
    render_sidebar()
    
    # Main content area
    if not st.session_state.data_generated:
        render_welcome_screen()
    else:
        render_dashboard()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <p><strong>Healthcare Data Analytics Platform</strong> | Enterprise Edition v2.0</p>
        <p>Built with Streamlit • Powered by Python • Based on "Healthcare Data Engineering & Data Science" by Muhammad Siddique</p>
        <p>Features: Data Engineering • ETL • Data Quality • Standardization • Medallion Architecture • ML • Analytics</p>
        <p style='font-size: 0.9rem; margin-top: 1rem;'>
            📚 <a href='README.md'>Documentation</a> | 
            🚀 <a href='QUICKSTART.md'>Quick Start</a> | 
            🎯 <a href='🎯_COMPLETE_USER_GUIDE.md'>User Guide</a> | 
            ✨ <a href='✨_NEW_STANDARDIZATION_FEATURES.md'>New Features</a>
        </p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
