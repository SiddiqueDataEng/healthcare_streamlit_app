"""
Outlier Detection Module
Implements multiple methods for detecting outliers in healthcare data
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from scipy import stats


class OutlierDetector:
    """Detect outliers using multiple methods"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.outliers = {}
        self.detection_log = []
    
    def detect_iqr(self, columns, multiplier=1.5):
        """
        Detect outliers using Interquartile Range (IQR) method
        
        Args:
            columns: List of column names to check
            multiplier: IQR multiplier (default 1.5, use 3.0 for extreme outliers)
        """
        for col in columns:
            if col not in self.df.columns or not pd.api.types.is_numeric_dtype(self.df[col]):
                continue
            
            Q1 = self.df[col].quantile(0.25)
            Q3 = self.df[col].quantile(0.75)
            IQR = Q3 - Q1
            
            lower_bound = Q1 - multiplier * IQR
            upper_bound = Q3 + multiplier * IQR
            
            outlier_mask = (self.df[col] < lower_bound) | (self.df[col] > upper_bound)
            outlier_count = outlier_mask.sum()
            
            self.outliers[col] = {
                'method': 'IQR',
                'mask': outlier_mask,
                'count': outlier_count,
                'lower_bound': lower_bound,
                'upper_bound': upper_bound,
                'outlier_values': self.df.loc[outlier_mask, col].tolist()
            }
            
            self.detection_log.append({
                'column': col,
                'method': 'IQR',
                'outliers_found': outlier_count,
                'percentage': (outlier_count / len(self.df)) * 100,
                'lower_bound': lower_bound,
                'upper_bound': upper_bound
            })
        
        return self
    
    def detect_zscore(self, columns, threshold=3):
        """
        Detect outliers using Z-score method
        
        Args:
            columns: List of column names to check
            threshold: Z-score threshold (default 3)
        """
        for col in columns:
            if col not in self.df.columns or not pd.api.types.is_numeric_dtype(self.df[col]):
                continue
            
            z_scores = np.abs(stats.zscore(self.df[col].dropna()))
            outlier_mask = pd.Series(False, index=self.df.index)
            outlier_mask.loc[self.df[col].notna()] = z_scores > threshold
            
            outlier_count = outlier_mask.sum()
            
            self.outliers[col] = {
                'method': 'Z-Score',
                'mask': outlier_mask,
                'count': outlier_count,
                'threshold': threshold,
                'outlier_values': self.df.loc[outlier_mask, col].tolist()
            }
            
            self.detection_log.append({
                'column': col,
                'method': 'Z-Score',
                'outliers_found': outlier_count,
                'percentage': (outlier_count / len(self.df)) * 100,
                'threshold': threshold
            })
        
        return self
    
    def detect_isolation_forest(self, columns, contamination=0.1):
        """
        Detect outliers using Isolation Forest
        
        Args:
            columns: List of column names to check
            contamination: Expected proportion of outliers (default 0.1)
        """
        numeric_cols = [col for col in columns if col in self.df.columns and pd.api.types.is_numeric_dtype(self.df[col])]
        
        if not numeric_cols:
            return self
        
        # Prepare data
        data = self.df[numeric_cols].dropna()
        
        if len(data) < 10:
            return self
        
        # Fit Isolation Forest
        iso_forest = IsolationForest(contamination=contamination, random_state=42)
        predictions = iso_forest.fit_predict(data)
        
        # -1 indicates outlier, 1 indicates inlier
        outlier_mask = pd.Series(False, index=self.df.index)
        outlier_mask.loc[data.index] = predictions == -1
        
        outlier_count = outlier_mask.sum()
        
        for col in numeric_cols:
            self.outliers[f'{col}_isolation'] = {
                'method': 'Isolation Forest',
                'mask': outlier_mask,
                'count': outlier_count,
                'contamination': contamination
            }
        
        self.detection_log.append({
            'column': ', '.join(numeric_cols),
            'method': 'Isolation Forest',
            'outliers_found': outlier_count,
            'percentage': (outlier_count / len(self.df)) * 100,
            'contamination': contamination
        })
        
        return self
    
    def detect_domain_specific(self, column, valid_range):
        """
        Detect outliers based on domain-specific valid ranges
        
        Args:
            column: Column name
            valid_range: Tuple of (min, max) valid values
        """
        if column not in self.df.columns:
            return self
        
        min_val, max_val = valid_range
        outlier_mask = (self.df[column] < min_val) | (self.df[column] > max_val)
        outlier_count = outlier_mask.sum()
        
        self.outliers[f'{column}_domain'] = {
            'method': 'Domain-Specific',
            'mask': outlier_mask,
            'count': outlier_count,
            'valid_range': valid_range,
            'outlier_values': self.df.loc[outlier_mask, column].tolist()
        }
        
        self.detection_log.append({
            'column': column,
            'method': 'Domain-Specific',
            'outliers_found': outlier_count,
            'percentage': (outlier_count / len(self.df)) * 100,
            'valid_range': f'{min_val} - {max_val}'
        })
        
        return self
    
    def get_outlier_summary(self):
        """Get summary of detected outliers"""
        if not self.detection_log:
            return pd.DataFrame()
        
        return pd.DataFrame(self.detection_log).sort_values('outliers_found', ascending=False)
    
    def get_outlier_details(self, column):
        """Get detailed information about outliers in a specific column"""
        if column not in self.outliers:
            return None
        
        outlier_info = self.outliers[column]
        mask = outlier_info['mask']
        
        details = self.df.loc[mask, [column]].copy()
        details['outlier_type'] = outlier_info['method']
        
        return details
    
    def handle_outliers(self, column, method='cap', custom_bounds=None):
        """
        Handle outliers using various methods
        
        Methods:
        - 'cap': Cap outliers at bounds
        - 'remove': Remove outlier rows
        - 'replace_mean': Replace with mean
        - 'replace_median': Replace with median
        - 'winsorize': Winsorize at percentiles
        """
        if column not in self.outliers:
            return self.df
        
        outlier_info = self.outliers[column]
        mask = outlier_info['mask']
        
        if method == 'cap':
            if custom_bounds:
                lower, upper = custom_bounds
            elif 'lower_bound' in outlier_info:
                lower = outlier_info['lower_bound']
                upper = outlier_info['upper_bound']
            else:
                lower = self.df[column].quantile(0.05)
                upper = self.df[column].quantile(0.95)
            
            self.df[column] = self.df[column].clip(lower=lower, upper=upper)
        
        elif method == 'remove':
            self.df = self.df[~mask]
        
        elif method == 'replace_mean':
            mean_val = self.df.loc[~mask, column].mean()
            self.df.loc[mask, column] = mean_val
        
        elif method == 'replace_median':
            median_val = self.df.loc[~mask, column].median()
            self.df.loc[mask, column] = median_val
        
        elif method == 'winsorize':
            lower_percentile = self.df[column].quantile(0.05)
            upper_percentile = self.df[column].quantile(0.95)
            self.df[column] = self.df[column].clip(lower=lower_percentile, upper=upper_percentile)
        
        return self.df
    
    def get_result(self):
        """Get the processed dataframe"""
        return self.df


def detect_healthcare_outliers(df):
    """
    Detect outliers specific to healthcare data
    
    Returns detector with pre-configured domain-specific rules
    """
    detector = OutlierDetector(df)
    
    # Age outliers (0-120 years)
    if 'age' in df.columns:
        detector.detect_domain_specific('age', (0, 120))
    
    # BMI outliers (10-70)
    if 'bmi' in df.columns:
        detector.detect_domain_specific('bmi', (10, 70))
    
    # Blood pressure outliers
    if 'systolic_bp' in df.columns:
        detector.detect_domain_specific('systolic_bp', (60, 250))
    if 'diastolic_bp' in df.columns:
        detector.detect_domain_specific('diastolic_bp', (40, 150))
    
    # Heart rate outliers (30-200 bpm)
    if 'heart_rate' in df.columns:
        detector.detect_domain_specific('heart_rate', (30, 200))
    
    # Temperature outliers (35-42 Celsius)
    if 'temperature' in df.columns:
        detector.detect_domain_specific('temperature', (35, 42))
    
    # Cost outliers (non-negative)
    cost_cols = [col for col in df.columns if 'cost' in col.lower()]
    for col in cost_cols:
        if pd.api.types.is_numeric_dtype(df[col]):
            detector.detect_domain_specific(col, (0, float('inf')))
    
    return detector
