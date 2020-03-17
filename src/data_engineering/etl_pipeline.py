"""
ETL Pipeline Module
Extract, Transform, Load pipeline for healthcare data
Based on concepts from "Healthcare Data Engineering & Data Science" by Muhammad Siddique
"""
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HealthcareETLPipeline:
    """
    ETL Pipeline for healthcare data processing
    Implements best practices from healthcare data engineering
    """
    
    def __init__(self, source_dir='data/raw', target_dir='data/processed'):
        self.source_dir = Path(source_dir)
        self.target_dir = Path(target_dir)
        self.target_dir.mkdir(parents=True, exist_ok=True)
        
        self.pipeline_log = []
        self.data_lineage = {}
        
    def extract(self, dataset_name):
        """
        Extract data from source
        
        Args:
            dataset_name: Name of dataset (e.g., 'patients', 'encounters')
        
        Returns:
            DataFrame with extracted data
        """
        logger.info(f"Extracting {dataset_name} data...")
        
        try:
            file_path = self.source_dir / f'{dataset_name}.csv'
            df = pd.read_csv(file_path)
            
            self.pipeline_log.append({
                'timestamp': datetime.now(),
                'stage': 'extract',
                'dataset': dataset_name,
                'status': 'success',
                'records': len(df),
                'columns': len(df.columns)
            })
            
            self.data_lineage[dataset_name] = {
                'source': str(file_path),
                'extracted_at': datetime.now(),
                'original_records': len(df),
                'original_columns': list(df.columns)
            }
            
            logger.info(f"✓ Extracted {len(df)} records from {dataset_name}")
            return df
            
        except Exception as e:
            logger.error(f"✗ Failed to extract {dataset_name}: {e}")
            self.pipeline_log.append({
                'timestamp': datetime.now(),
                'stage': 'extract',
                'dataset': dataset_name,
                'status': 'failed',
                'error': str(e)
            })
            return None
    
    def transform_patients(self, df):
        """
        Transform patient data
        
        Transformations:
        - Standardize gender values
        - Calculate age from birthdate
        - Standardize race/ethnicity
        - Clean contact information
        """
        logger.info("Transforming patient data...")
        
        df_transformed = df.copy()
        
        # Standardize gender
        if 'gender' in df_transformed.columns:
            gender_map = {
                'M': 'Male', 'm': 'Male', 'Male': 'Male',
                'F': 'Female', 'f': 'Female', 'Female': 'Female'
            }
            df_transformed['gender'] = df_transformed['gender'].map(gender_map)
        
        # Calculate age
        if 'birthdate' in df_transformed.columns:
            df_transformed['birthdate'] = pd.to_datetime(df_transformed['birthdate'], errors='coerce')
            df_transformed['age'] = (datetime.now() - df_transformed['birthdate']).dt.days // 365
        
        # Standardize race
        if 'race' in df_transformed.columns:
            df_transformed['race'] = df_transformed['race'].str.title()
        
        # Standardize ethnicity
        if 'ethnicity' in df_transformed.columns:
            df_transformed['ethnicity'] = df_transformed['ethnicity'].str.title()
        
        # Standardize state codes
        if 'state' in df_transformed.columns:
            df_transformed['state'] = df_transformed['state'].str.upper()
        
        self.pipeline_log.append({
            'timestamp': datetime.now(),
            'stage': 'transform',
            'dataset': 'patients',
            'status': 'success',
            'transformations': ['gender_standardization', 'age_calculation', 'race_standardization']
        })
        
        logger.info("✓ Patient data transformed")
        return df_transformed
    
    def transform_encounters(self, df):
        """
        Transform encounter data
        
        Transformations:
        - Standardize encounter class
        - Calculate length of stay
        - Handle negative costs
        - Parse dates
        """
        logger.info("Transforming encounter data...")
        
        df_transformed = df.copy()
        
        # Standardize encounter class
        if 'encounter_class' in df_transformed.columns:
            class_map = {
                'ambulatory': 'Ambulatory',
                'AMBULATORY': 'Ambulatory',
                'emergency': 'Emergency',
                'Emergency': 'Emergency',
                'inpatient': 'Inpatient',
                'outpatient': 'Outpatient'
            }
            df_transformed['encounter_class'] = df_transformed['encounter_class'].map(
                lambda x: class_map.get(x, x) if pd.notna(x) else x
            )
        
        # Parse dates
        if 'start_date' in df_transformed.columns:
            df_transformed['start_date'] = pd.to_datetime(df_transformed['start_date'], errors='coerce')
        if 'end_date' in df_transformed.columns:
            df_transformed['end_date'] = pd.to_datetime(df_transformed['end_date'], errors='coerce')
        
        # Calculate length of stay
        if 'start_date' in df_transformed.columns and 'end_date' in df_transformed.columns:
            df_transformed['length_of_stay_days'] = (
                df_transformed['end_date'] - df_transformed['start_date']
            ).dt.days
        
        # Handle negative costs
        if 'total_cost' in df_transformed.columns:
            df_transformed.loc[df_transformed['total_cost'] < 0, 'total_cost'] = np.nan
        
        self.pipeline_log.append({
            'timestamp': datetime.now(),
            'stage': 'transform',
            'dataset': 'encounters',
            'status': 'success',
            'transformations': ['class_standardization', 'los_calculation', 'cost_validation']
        })
        
        logger.info("✓ Encounter data transformed")
        return df_transformed
    
    def transform_conditions(self, df):
        """
        Transform condition data
        
        Transformations:
        - Standardize ICD codes
        - Clean descriptions
        - Standardize severity
        """
        logger.info("Transforming condition data...")
        
        df_transformed = df.copy()
        
        # Clean descriptions (remove typos)
        if 'description' in df_transformed.columns:
            df_transformed['description'] = df_transformed['description'].str.replace('3', 'e')
            df_transformed['description'] = df_transformed['description'].str.replace('@', 'a')
        
        # Standardize severity
        if 'severity' in df_transformed.columns:
            df_transformed['severity'] = df_transformed['severity'].str.title()
        
        # Parse onset date
        if 'onset_date' in df_transformed.columns:
            df_transformed['onset_date'] = pd.to_datetime(df_transformed['onset_date'], errors='coerce')
        
        self.pipeline_log.append({
            'timestamp': datetime.now(),
            'stage': 'transform',
            'dataset': 'conditions',
            'status': 'success',
            'transformations': ['description_cleaning', 'severity_standardization']
        })
        
        logger.info("✓ Condition data transformed")
        return df_transformed
    
    def transform_medications(self, df):
        """
        Transform medication data
        
        Transformations:
        - Handle negative costs
        - Parse dates
        - Standardize frequency
        """
        logger.info("Transforming medication data...")
        
        df_transformed = df.copy()
        
        # Handle negative costs
        if 'cost' in df_transformed.columns:
            df_transformed.loc[df_transformed['cost'] < 0, 'cost'] = np.nan
        
        # Parse dates
        if 'start_date' in df_transformed.columns:
            df_transformed['start_date'] = pd.to_datetime(df_transformed['start_date'], errors='coerce')
        if 'end_date' in df_transformed.columns:
            df_transformed['end_date'] = pd.to_datetime(df_transformed['end_date'], errors='coerce')
        
        # Standardize frequency
        if 'frequency' in df_transformed.columns:
            df_transformed['frequency'] = df_transformed['frequency'].str.title()
        
        self.pipeline_log.append({
            'timestamp': datetime.now(),
            'stage': 'transform',
            'dataset': 'medications',
            'status': 'success',
            'transformations': ['cost_validation', 'frequency_standardization']
        })
        
        logger.info("✓ Medication data transformed")
        return df_transformed
    
    def load(self, df, dataset_name):
        """
        Load transformed data to target
        
        Args:
            df: Transformed DataFrame
            dataset_name: Name of dataset
        """
        logger.info(f"Loading {dataset_name} data...")
        
        try:
            output_path = self.target_dir / f'{dataset_name}_processed.csv'
            df.to_csv(output_path, index=False)
            
            self.pipeline_log.append({
                'timestamp': datetime.now(),
                'stage': 'load',
                'dataset': dataset_name,
                'status': 'success',
                'records': len(df),
                'output_path': str(output_path)
            })
            
            # Update lineage
            if dataset_name in self.data_lineage:
                self.data_lineage[dataset_name]['loaded_at'] = datetime.now()
                self.data_lineage[dataset_name]['final_records'] = len(df)
                self.data_lineage[dataset_name]['final_columns'] = list(df.columns)
                self.data_lineage[dataset_name]['target'] = str(output_path)
            
            logger.info(f"✓ Loaded {len(df)} records to {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"✗ Failed to load {dataset_name}: {e}")
            self.pipeline_log.append({
                'timestamp': datetime.now(),
                'stage': 'load',
                'dataset': dataset_name,
                'status': 'failed',
                'error': str(e)
            })
            return False
    
    def run_pipeline(self, dataset_name):
        """
        Run complete ETL pipeline for a dataset
        
        Args:
            dataset_name: Name of dataset to process
        
        Returns:
            Processed DataFrame or None if failed
        """
        logger.info(f"Starting ETL pipeline for {dataset_name}...")
        
        # Extract
        df = self.extract(dataset_name)
        if df is None:
            return None
        
        # Transform based on dataset type
        transform_methods = {
            'patients': self.transform_patients,
            'encounters': self.transform_encounters,
            'conditions': self.transform_conditions,
            'medications': self.transform_medications,
            'observations': lambda x: x  # No specific transformations yet
        }
        
        transform_method = transform_methods.get(dataset_name, lambda x: x)
        df_transformed = transform_method(df)
        
        # Load
        success = self.load(df_transformed, dataset_name)
        
        if success:
            logger.info(f"✓ ETL pipeline completed for {dataset_name}")
            return df_transformed
        else:
            logger.error(f"✗ ETL pipeline failed for {dataset_name}")
            return None
    
    def run_all_pipelines(self):
        """Run ETL pipeline for all datasets"""
        datasets = ['patients', 'encounters', 'conditions', 'medications', 'observations']
        results = {}
        
        for dataset in datasets:
            results[dataset] = self.run_pipeline(dataset)
        
        return results
    
    def get_pipeline_log(self):
        """Get pipeline execution log"""
        return pd.DataFrame(self.pipeline_log)
    
    def get_data_lineage(self):
        """Get data lineage information"""
        return self.data_lineage
    
    def get_pipeline_summary(self):
        """Get summary of pipeline execution"""
        log_df = self.get_pipeline_log()
        
        if len(log_df) == 0:
            return "No pipeline executions yet"
        
        summary = {
            'total_executions': len(log_df),
            'successful': len(log_df[log_df['status'] == 'success']),
            'failed': len(log_df[log_df['status'] == 'failed']),
            'datasets_processed': log_df['dataset'].nunique(),
            'last_execution': log_df['timestamp'].max()
        }
        
        return summary


if __name__ == '__main__':
    # Example usage
    pipeline = HealthcareETLPipeline()
    results = pipeline.run_all_pipelines()
    
    print("\nPipeline Summary:")
    print(pipeline.get_pipeline_summary())
    
    print("\nPipeline Log:")
    print(pipeline.get_pipeline_log())
