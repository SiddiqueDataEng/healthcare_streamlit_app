"""
Missing Data Handler
Implements various strategies for handling missing data
"""
import pandas as pd
import numpy as np
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer


class MissingDataHandler:
    """Handle missing data with multiple imputation strategies"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.original_df = df.copy()
        self.imputation_log = []
    
    def get_missing_summary(self):
        """Get summary of missing data"""
        missing_count = self.df.isna().sum()
        missing_percent = (missing_count / len(self.df)) * 100
        
        summary = pd.DataFrame({
            'Column': missing_count.index,
            'Missing Count': missing_count.values,
            'Missing %': missing_percent.values,
            'Data Type': self.df.dtypes.values
        })
        
        return summary[summary['Missing Count'] > 0].sort_values('Missing Count', ascending=False)
    
    def impute_mean(self, columns):
        """Impute missing values with mean"""
        for col in columns:
            if col in self.df.columns and pd.api.types.is_numeric_dtype(self.df[col]):
                mean_value = self.df[col].mean()
                missing_count = self.df[col].isna().sum()
                self.df[col].fillna(mean_value, inplace=True)
                self.imputation_log.append({
                    'column': col,
                    'method': 'mean',
                    'value': mean_value,
                    'count': missing_count
                })
        return self
    
    def impute_median(self, columns):
        """Impute missing values with median"""
        for col in columns:
            if col in self.df.columns and pd.api.types.is_numeric_dtype(self.df[col]):
                median_value = self.df[col].median()
                missing_count = self.df[col].isna().sum()
                self.df[col].fillna(median_value, inplace=True)
                self.imputation_log.append({
                    'column': col,
                    'method': 'median',
                    'value': median_value,
                    'count': missing_count
                })
        return self
    
    def impute_mode(self, columns):
        """Impute missing values with mode"""
        for col in columns:
            if col in self.df.columns:
                mode_value = self.df[col].mode()[0] if not self.df[col].mode().empty else None
                if mode_value is not None:
                    missing_count = self.df[col].isna().sum()
                    self.df[col].fillna(mode_value, inplace=True)
                    self.imputation_log.append({
                        'column': col,
                        'method': 'mode',
                        'value': mode_value,
                        'count': missing_count
                    })
        return self
    
    def impute_forward_fill(self, columns):
        """Forward fill missing values"""
        for col in columns:
            if col in self.df.columns:
                missing_count = self.df[col].isna().sum()
                self.df[col].fillna(method='ffill', inplace=True)
                self.imputation_log.append({
                    'column': col,
                    'method': 'forward_fill',
                    'value': 'Previous value',
                    'count': missing_count
                })
        return self
    
    def impute_backward_fill(self, columns):
        """Backward fill missing values"""
        for col in columns:
            if col in self.df.columns:
                missing_count = self.df[col].isna().sum()
                self.df[col].fillna(method='bfill', inplace=True)
                self.imputation_log.append({
                    'column': col,
                    'method': 'backward_fill',
                    'value': 'Next value',
                    'count': missing_count
                })
        return self
    
    def impute_constant(self, columns, value):
        """Impute missing values with a constant"""
        for col in columns:
            if col in self.df.columns:
                missing_count = self.df[col].isna().sum()
                self.df[col].fillna(value, inplace=True)
                self.imputation_log.append({
                    'column': col,
                    'method': 'constant',
                    'value': value,
                    'count': missing_count
                })
        return self
    
    def impute_knn(self, columns, n_neighbors=5):
        """Impute missing values using KNN"""
        numeric_cols = [col for col in columns if col in self.df.columns and pd.api.types.is_numeric_dtype(self.df[col])]
        
        if numeric_cols:
            imputer = KNNImputer(n_neighbors=n_neighbors)
            self.df[numeric_cols] = imputer.fit_transform(self.df[numeric_cols])
            
            for col in numeric_cols:
                self.imputation_log.append({
                    'column': col,
                    'method': f'knn (k={n_neighbors})',
                    'value': 'KNN imputed',
                    'count': self.original_df[col].isna().sum()
                })
        return self
    
    def impute_iterative(self, columns, max_iter=10):
        """Impute missing values using iterative imputation (MICE)"""
        numeric_cols = [col for col in columns if col in self.df.columns and pd.api.types.is_numeric_dtype(self.df[col])]
        
        if numeric_cols:
            imputer = IterativeImputer(max_iter=max_iter, random_state=42)
            self.df[numeric_cols] = imputer.fit_transform(self.df[numeric_cols])
            
            for col in numeric_cols:
                self.imputation_log.append({
                    'column': col,
                    'method': f'iterative (MICE)',
                    'value': 'Iteratively imputed',
                    'count': self.original_df[col].isna().sum()
                })
        return self
    
    def drop_missing_rows(self, columns=None, threshold=None):
        """Drop rows with missing values"""
        initial_count = len(self.df)
        
        if columns:
            self.df.dropna(subset=columns, inplace=True)
        elif threshold:
            self.df.dropna(thresh=threshold, inplace=True)
        else:
            self.df.dropna(inplace=True)
        
        dropped_count = initial_count - len(self.df)
        self.imputation_log.append({
            'column': 'All' if not columns else ', '.join(columns),
            'method': 'drop_rows',
            'value': f'{dropped_count} rows dropped',
            'count': dropped_count
        })
        return self
    
    def drop_missing_columns(self, threshold=0.5):
        """Drop columns with missing values above threshold"""
        missing_percent = self.df.isna().sum() / len(self.df)
        cols_to_drop = missing_percent[missing_percent > threshold].index.tolist()
        
        if cols_to_drop:
            self.df.drop(columns=cols_to_drop, inplace=True)
            self.imputation_log.append({
                'column': ', '.join(cols_to_drop),
                'method': 'drop_columns',
                'value': f'{len(cols_to_drop)} columns dropped',
                'count': len(cols_to_drop)
            })
        return self
    
    def get_imputation_log(self):
        """Get log of all imputation operations"""
        return pd.DataFrame(self.imputation_log)
    
    def get_result(self):
        """Get the imputed dataframe"""
        return self.df
    
    def compare_before_after(self):
        """Compare missing data before and after imputation"""
        before = self.original_df.isna().sum()
        after = self.df.isna().sum()
        
        comparison = pd.DataFrame({
            'Column': before.index,
            'Before': before.values,
            'After': after.values,
            'Improved': before.values - after.values
        })
        
        return comparison[comparison['Before'] > 0].sort_values('Improved', ascending=False)


def auto_impute(df, strategy='smart'):
    """
    Automatically impute missing data based on strategy
    
    Strategies:
    - 'smart': Use appropriate method based on data type and distribution
    - 'simple': Use mean/mode for all columns
    - 'advanced': Use KNN/iterative imputation
    """
    handler = MissingDataHandler(df)
    
    if strategy == 'simple':
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        handler.impute_mean(numeric_cols)
        handler.impute_mode(categorical_cols)
    
    elif strategy == 'advanced':
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        handler.impute_knn(numeric_cols, n_neighbors=5)
        handler.impute_mode(categorical_cols)
    
    elif strategy == 'smart':
        for col in df.columns:
            missing_pct = df[col].isna().sum() / len(df)
            
            if missing_pct == 0:
                continue
            elif missing_pct > 0.5:
                # Too many missing values, consider dropping
                continue
            elif pd.api.types.is_numeric_dtype(df[col]):
                # Use median for numeric columns (robust to outliers)
                handler.impute_median([col])
            else:
                # Use mode for categorical columns
                handler.impute_mode([col])
    
    return handler.get_result()
