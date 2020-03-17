# Healthcare Data Analytics Platform - Streamlit Edition

A comprehensive, production-ready healthcare data analytics platform built with Streamlit, featuring end-to-end data engineering, ETL pipelines, data quality management, advanced analytics, and machine learning.

## 🎯 Project Overview

This full-stack healthcare analytics application provides:

- **Data Engineering**: Complete ETL pipeline with data validation
- **Data Quality**: Missing data handling, outlier detection, data correction
- **Data Transformation**: Feature engineering, normalization, aggregation
- **Analytics & Visualization**: Interactive dashboards and insights
- **Machine Learning**: Predictive models for readmission, cost, and risk
- **Real-time Processing**: Live data ingestion and analysis

## 🏗️ Architecture

```
Data Sources → ETL Pipeline → Data Quality → Transformation → Analytics → ML Models → Streamlit UI
```

## 📁 Project Structure

```
healthcare_streamlit_app/
├── app.py                      # Main Streamlit application
├── setup.bat                   # Windows setup script
├── run.bat                     # Run application script
├── requirements.txt            # Python dependencies
├── config/
│   └── config.yaml            # Configuration settings
├── data/
│   ├── raw/                   # Raw data files
│   ├── processed/             # Cleaned data
│   └── models/                # Trained ML models
├── src/
│   ├── data_engineering/
│   │   ├── etl_pipeline.py    # ETL orchestration
│   │   ├── data_ingestion.py  # Data loading
│   │   └── data_validator.py  # Data validation
│   ├── data_quality/
│   │   ├── missing_handler.py # Missing data imputation
│   │   ├── outlier_detector.py # Outlier detection
│   │   └── data_corrector.py  # Data correction
│   ├── transformation/
│   │   ├── feature_engineer.py # Feature engineering
│   │   └── data_transformer.py # Data transformation
│   ├── analytics/
│   │   ├── patient_analytics.py # Patient analysis
│   │   ├── cost_analytics.py   # Cost analysis
│   │   └── clinical_analytics.py # Clinical metrics
│   ├── ml_models/
│   │   ├── readmission_model.py # Readmission prediction
│   │   ├── cost_model.py       # Cost prediction
│   │   └── risk_model.py       # Risk stratification
│   └── utils/
│       ├── data_generator.py   # Synthetic data generation
│       └── helpers.py          # Utility functions
└── pages/
    ├── 01_📊_Data_Overview.py
    ├── 02_🔧_ETL_Pipeline.py
    ├── 03_✨_Data_Quality.py
    ├── 04_🔄_Transformation.py
    ├── 05_📈_Analytics.py
    └── 06_🤖_ML_Models.py
```

## 🚀 Quick Start

### Windows Setup

1. **Run Setup Script**
   ```cmd
   setup.bat
   ```
   This will:
   - Create virtual environment
   - Install all dependencies
   - Generate sample data
   - Initialize configuration

2. **Run Application**
   ```cmd
   run.bat
   ```
   The app will open at `http://localhost:8501`

### Manual Setup

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run app.py
```

## 📊 Features

### 1. Data Engineering & ETL
- **Data Ingestion**: Load from CSV, Excel, databases
- **Data Validation**: Schema validation, type checking
- **ETL Pipeline**: Automated extract, transform, load
- **Data Lineage**: Track data transformations

### 2. Data Quality Management
- **Missing Data Handling**:
  - Mean/Median/Mode imputation
  - Forward/Backward fill
  - KNN imputation
  - Predictive imputation
- **Outlier Detection**:
  - IQR method
  - Z-score method
  - Isolation Forest
- **Data Correction**:
  - Format standardization
  - Duplicate removal
  - Constraint validation

### 3. Data Transformation
- **Feature Engineering**:
  - Age groups, BMI categories
  - Encounter frequency
  - Medication counts
  - Comorbidity scores
- **Normalization**: Min-Max, Z-score, Robust scaling
- **Aggregation**: Patient-level, time-based summaries

### 4. Analytics & Insights
- **Patient Analytics**:
  - Demographics distribution
  - Encounter patterns
  - Readmission rates
  - Length of stay analysis
- **Cost Analytics**:
  - Total cost trends
  - Cost by department
  - High-cost patients
  - Cost prediction
- **Clinical Analytics**:
  - Diagnosis patterns
  - Medication usage
  - Vital signs trends
  - Comorbidity analysis

### 5. Machine Learning Models
- **Readmission Prediction**:
  - 30-day readmission risk
  - Feature importance
  - Model performance metrics
- **Cost Prediction**:
  - Healthcare cost forecasting
  - Cost drivers analysis
- **Risk Stratification**:
  - Patient risk scoring
  - High-risk identification

## 🎨 User Interface

### Dashboard Pages

1. **Home**: Overview and quick stats
2. **Data Overview**: Explore raw and processed data
3. **ETL Pipeline**: Monitor data pipeline execution
4. **Data Quality**: View and fix data quality issues
5. **Transformation**: Apply feature engineering
6. **Analytics**: Interactive visualizations and insights
7. **ML Models**: Train and evaluate predictive models

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly, Matplotlib, Seaborn
- **Machine Learning**: Scikit-learn, XGBoost
- **Data Quality**: Great Expectations (optional)
- **Database**: SQLite (built-in), PostgreSQL (optional)

## 📈 Sample Use Cases

1. **Hospital Administrator**: Monitor readmission rates and identify improvement areas
2. **Data Analyst**: Explore patient demographics and encounter patterns
3. **Data Engineer**: Build and monitor ETL pipelines
4. **Data Scientist**: Train ML models for predictive analytics
5. **Quality Manager**: Track and improve data quality metrics

## 🔒 Data Privacy

- Uses synthetic data generated with Faker
- No real patient information
- HIPAA-compliant data handling practices
- Configurable data anonymization

## 📚 Documentation

- **User Guide**: See `docs/user_guide.md`
- **Developer Guide**: See `docs/developer_guide.md`
- **API Reference**: See `docs/api_reference.md`

## 🤝 Contributing

This is a learning and demonstration project. Feel free to:
- Add new analytics modules
- Implement additional ML models
- Enhance visualizations
- Improve data quality checks

## 📄 License

MIT License

## 🙏 Acknowledgments

- Based on concepts from "Healthcare Data Engineering & Data Science" by Muhammad Siddique
- Synthetic data generation inspired by Synthea
- Healthcare analytics best practices from HIMSS and AHIMA

---

**Built with ❤️ for Healthcare Data Science**
