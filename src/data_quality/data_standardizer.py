"""
Data Standardizer & Column Mapper
Contextual data cleaning and transformation based on column types and healthcare domain
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ColumnMapper:
    """Map and standardize column values based on domain knowledge"""
    
    # Gender standardization mappings
    GENDER_MAPPINGS = {
        'female': 'Female',
        'f': 'Female',
        'woman': 'Female',
        'w': 'Female',
        'girl': 'Female',
        'male': 'Male',
        'm': 'Male',
        'man': 'Male',
        'boy': 'Male',
        'other': 'Other',
        'o': 'Other',
        'unknown': 'Unknown',
        'u': 'Unknown',
        'none': None,
        'null': None,
        'na': None,
        '': None,
    }
    
    # Race standardization mappings
    RACE_MAPPINGS = {
        'white': 'White',
        'caucasian': 'White',
        'black': 'Black',
        'african american': 'Black',
        'aa': 'Black',
        'hispanic': 'Hispanic',
        'latino': 'Hispanic',
        'latin': 'Hispanic',
        'asian': 'Asian',
        'asian american': 'Asian',
        'native american': 'Native American',
        'american indian': 'Native American',
        'pacific islander': 'Pacific Islander',
        'hawaiian': 'Pacific Islander',
        'middle eastern': 'Middle Eastern',
        'north african': 'North African',
        'other': 'Other',
        'multiracial': 'Multiracial',
        'mixed': 'Multiracial',
        'unknown': 'Unknown',
        'none': None,
    }
    
    # Ethnicity standardization mappings
    ETHNICITY_MAPPINGS = {
        'hispanic': 'Hispanic',
        'latino': 'Hispanic',
        'latin': 'Hispanic',
        'non-hispanic': 'Non-Hispanic',
        'non hispanic': 'Non-Hispanic',
        'not hispanic': 'Non-Hispanic',
        'unknown': 'Unknown',
        'other': 'Other',
        'none': None,
    }
    
    # Encounter class standardization
    ENCOUNTER_CLASS_MAPPINGS = {
        'inpatient': 'inpatient',
        'ip': 'inpatient',
        'admission': 'inpatient',
        'outpatient': 'outpatient',
        'op': 'outpatient',
        'office visit': 'outpatient',
        'emergency': 'emergency',
        'er': 'emergency',
        'ed': 'emergency',
        'urgent care': 'urgent care',
        'uc': 'urgent care',
        'ambulatory': 'ambulatory',
        'amb': 'ambulatory',
        'telehealth': 'telehealth',
        'virtual': 'telehealth',
        'home health': 'home health',
        'hh': 'home health',
    }
    
    # Marital status standardization
    MARITAL_STATUS_MAPPINGS = {
        'married': 'Married',
        'm': 'Married',
        'single': 'Single',
        's': 'Single',
        'divorced': 'Divorced',
        'd': 'Divorced',
        'widowed': 'Widowed',
        'w': 'Widowed',
        'domestic partnership': 'Domestic Partnership',
        'dp': 'Domestic Partnership',
        'unknown': 'Unknown',
        'none': None,
    }
    
    # State abbreviations (US)
    STATE_MAPPINGS = {
        'alabama': 'AL', 'alaska': 'AK', 'arizona': 'AZ', 'arkansas': 'AR',
        'california': 'CA', 'colorado': 'CO', 'connecticut': 'CT', 'delaware': 'DE',
        'florida': 'FL', 'georgia': 'GA', 'hawaii': 'HI', 'idaho': 'ID',
        'illinois': 'IL', 'indiana': 'IN', 'iowa': 'IA', 'kansas': 'KS',
        'kentucky': 'KY', 'louisiana': 'LA', 'maine': 'ME', 'maryland': 'MD',
        'massachusetts': 'MA', 'michigan': 'MI', 'minnesota': 'MN', 'mississippi': 'MS',
        'missouri': 'MO', 'montana': 'MT', 'nebraska': 'NE', 'nevada': 'NV',
        'new hampshire': 'NH', 'new jersey': 'NJ', 'new mexico': 'NM', 'new york': 'NY',
        'north carolina': 'NC', 'north dakota': 'ND', 'ohio': 'OH', 'oklahoma': 'OK',
        'oregon': 'OR', 'pennsylvania': 'PA', 'rhode island': 'RI', 'south carolina': 'SC',
        'south dakota': 'SD', 'tennessee': 'TN', 'texas': 'TX', 'utah': 'UT',
        'vermont': 'VT', 'virginia': 'VA', 'washington': 'WA', 'west virginia': 'WV',
        'wisconsin': 'WI', 'wyoming': 'WY',
    }
    
    # Boolean mappings
    BOOLEAN_MAPPINGS = {
        'yes': True, 'y': True, 'true': True, '1': True, 1: True,
        'no': False, 'n': False, 'false': False, '0': False, 0: False,
    }
    
    @staticmethod
    def standardize_value(value, mapping_dict: Dict) -> Optional[str]:
        """Standardize a value using a mapping dictionary"""
        if pd.isna(value) or value is None or value == '':
            return None
        
        # Convert to string and lowercase for comparison
        str_value = str(value).strip().lower()
        
        # Check if value exists in mapping
        if str_value in mapping_dict:
            return mapping_dict[str_value]
        
        # Return original if no mapping found
        return value
    
    @staticmethod
    def standardize_gender(series: pd.Series) -> pd.Series:
        """Standardize gender column"""
        return series.apply(lambda x: ColumnMapper.standardize_value(x, ColumnMapper.GENDER_MAPPINGS))
    
    @staticmethod
    def standardize_race(series: pd.Series) -> pd.Series:
        """Standardize race column"""
        return series.apply(lambda x: ColumnMapper.standardize_value(x, ColumnMapper.RACE_MAPPINGS))
    
    @staticmethod
    def standardize_ethnicity(series: pd.Series) -> pd.Series:
        """Standardize ethnicity column"""
        return series.apply(lambda x: ColumnMapper.standardize_value(x, ColumnMapper.ETHNICITY_MAPPINGS))
    
    @staticmethod
    def standardize_encounter_class(series: pd.Series) -> pd.Series:
        """Standardize encounter class column"""
        return series.apply(lambda x: ColumnMapper.standardize_value(x, ColumnMapper.ENCOUNTER_CLASS_MAPPINGS))
    
    @staticmethod
    def standardize_marital_status(series: pd.Series) -> pd.Series:
        """Standardize marital status column"""
        return series.apply(lambda x: ColumnMapper.standardize_value(x, ColumnMapper.MARITAL_STATUS_MAPPINGS))
    
    @staticmethod
    def standardize_state(series: pd.Series) -> pd.Series:
        """Standardize state column to abbreviations"""
        def convert_state(value):
            if pd.isna(value) or value is None:
                return None
            str_value = str(value).strip().lower()
            # If already 2 chars and uppercase, likely already abbreviated
            if len(str_value) == 2:
                return str_value.upper()
            return ColumnMapper.STATE_MAPPINGS.get(str_value, value)
        
        return series.apply(convert_state)
    
    @staticmethod
    def standardize_boolean(series: pd.Series) -> pd.Series:
        """Standardize boolean column"""
        return series.apply(lambda x: ColumnMapper.standardize_value(x, ColumnMapper.BOOLEAN_MAPPINGS))


class DataStandardizer:
    """Main data standardization engine"""
    
    # Column type detection patterns
    COLUMN_PATTERNS = {
        'gender': ['gender', 'sex', 'biological_sex'],
        'race': ['race', 'racial'],
        'ethnicity': ['ethnicity', 'ethnic'],
        'encounter_class': ['encounter_class', 'encounter_type', 'visit_type', 'class'],
        'marital_status': ['marital_status', 'marital', 'marital_stat'],
        'state': ['state', 'state_code', 'state_abbr', 'st'],
        'boolean': ['active', 'is_', 'has_', 'flag', 'indicator'],
    }
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.original_df = df.copy()
        self.transformations_log = []
        self.column_mappings = {}
        self._detect_column_types()
    
    def _detect_column_types(self):
        """Detect column types based on naming patterns"""
        for col in self.df.columns:
            col_lower = col.lower()
            
            for col_type, patterns in self.COLUMN_PATTERNS.items():
                if any(pattern in col_lower for pattern in patterns):
                    self.column_mappings[col] = col_type
                    break
    
    def get_column_mappings(self) -> Dict[str, str]:
        """Get detected column mappings"""
        return self.column_mappings
    
    def standardize_column(self, column: str, col_type: str = None) -> Tuple[pd.Series, Dict]:
        """
        Standardize a specific column
        
        Returns:
            Tuple of (standardized_series, transformation_stats)
        """
        if column not in self.df.columns:
            logger.warning(f"Column {column} not found")
            return self.df[column], {}
        
        original_series = self.df[column].copy()
        stats = {
            'column': column,
            'original_unique': original_series.nunique(),
            'original_nulls': original_series.isna().sum(),
            'transformations': []
        }
        
        # Detect column type if not provided
        if col_type is None:
            col_type = self.column_mappings.get(column)
        
        # Apply standardization based on type
        if col_type == 'gender':
            standardized = ColumnMapper.standardize_gender(original_series)
            stats['transformations'].append('Gender standardization')
        
        elif col_type == 'race':
            standardized = ColumnMapper.standardize_race(original_series)
            stats['transformations'].append('Race standardization')
        
        elif col_type == 'ethnicity':
            standardized = ColumnMapper.standardize_ethnicity(original_series)
            stats['transformations'].append('Ethnicity standardization')
        
        elif col_type == 'encounter_class':
            standardized = ColumnMapper.standardize_encounter_class(original_series)
            stats['transformations'].append('Encounter class standardization')
        
        elif col_type == 'marital_status':
            standardized = ColumnMapper.standardize_marital_status(original_series)
            stats['transformations'].append('Marital status standardization')
        
        elif col_type == 'state':
            standardized = ColumnMapper.standardize_state(original_series)
            stats['transformations'].append('State standardization')
        
        elif col_type == 'boolean':
            standardized = ColumnMapper.standardize_boolean(original_series)
            stats['transformations'].append('Boolean standardization')
        
        else:
            standardized = original_series
            stats['transformations'].append('No standardization applied')
        
        # Calculate stats
        stats['standardized_unique'] = standardized.nunique()
        stats['standardized_nulls'] = standardized.isna().sum()
        stats['values_changed'] = (original_series != standardized).sum()
        
        return standardized, stats
    
    def standardize_all(self) -> Tuple[pd.DataFrame, List[Dict]]:
        """Standardize all detected columns"""
        standardized_df = self.df.copy()
        all_stats = []
        
        for column, col_type in self.column_mappings.items():
            standardized_series, stats = self.standardize_column(column, col_type)
            standardized_df[column] = standardized_series
            all_stats.append(stats)
            
            logger.info(f"Standardized {column} ({col_type}): {stats['values_changed']} values changed")
        
        self.df = standardized_df
        self.transformations_log = all_stats
        
        return standardized_df, all_stats
    
    def get_transformation_summary(self) -> pd.DataFrame:
        """Get summary of all transformations"""
        if not self.transformations_log:
            return pd.DataFrame()
        
        summary_data = []
        for stats in self.transformations_log:
            summary_data.append({
                'Column': stats['column'],
                'Transformation': ', '.join(stats['transformations']),
                'Original Unique': stats['original_unique'],
                'Standardized Unique': stats['standardized_unique'],
                'Values Changed': stats['values_changed'],
                'Original Nulls': stats['original_nulls'],
                'Standardized Nulls': stats['standardized_nulls']
            })
        
        return pd.DataFrame(summary_data)
    
    def get_before_after_comparison(self, column: str) -> pd.DataFrame:
        """Get before/after comparison for a column"""
        if column not in self.original_df.columns:
            return pd.DataFrame()
        
        comparison = pd.DataFrame({
            'Original': self.original_df[column].value_counts().head(10),
            'Standardized': self.df[column].value_counts().head(10)
        }).fillna(0).astype(int)
        
        return comparison
    
    def get_standardized_df(self) -> pd.DataFrame:
        """Get the standardized dataframe"""
        return self.df
    
    def get_original_df(self) -> pd.DataFrame:
        """Get the original dataframe"""
        return self.original_df


class DataQualityCorrector:
    """Correct data quality issues contextually"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.corrections_log = []
    
    def fix_case_inconsistencies(self, columns: List[str] = None) -> pd.DataFrame:
        """Fix case inconsistencies in text columns"""
        if columns is None:
            columns = self.df.select_dtypes(include=['object']).columns
        
        for col in columns:
            if col in self.df.columns:
                # Title case for names
                if any(x in col.lower() for x in ['name', 'first', 'last']):
                    self.df[col] = self.df[col].apply(
                        lambda x: x.title() if pd.notna(x) else x
                    )
                    self.corrections_log.append(f"Applied title case to {col}")
        
        return self.df
    
    def fix_whitespace(self, columns: List[str] = None) -> pd.DataFrame:
        """Fix leading/trailing whitespace"""
        if columns is None:
            columns = self.df.select_dtypes(include=['object']).columns
        
        for col in columns:
            if col in self.df.columns:
                self.df[col] = self.df[col].apply(
                    lambda x: x.strip() if isinstance(x, str) else x
                )
        
        self.corrections_log.append(f"Fixed whitespace in {len(columns)} columns")
        return self.df
    
    def fix_phone_format(self, column: str, format_type: str = 'US') -> pd.DataFrame:
        """Standardize phone number format"""
        if column not in self.df.columns:
            return self.df
        
        def format_phone(phone):
            if pd.isna(phone) or phone is None:
                return None
            
            # Remove all non-digits
            digits = ''.join(filter(str.isdigit, str(phone)))
            
            if format_type == 'US':
                if len(digits) == 10:
                    return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
                elif len(digits) == 11 and digits[0] == '1':
                    return f"({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
            
            return phone
        
        self.df[column] = self.df[column].apply(format_phone)
        self.corrections_log.append(f"Formatted phone numbers in {column}")
        
        return self.df
    
    def fix_zip_code_format(self, column: str) -> pd.DataFrame:
        """Standardize zip code format"""
        if column not in self.df.columns:
            return self.df
        
        def format_zip(zip_code):
            if pd.isna(zip_code) or zip_code is None:
                return None
            
            # Remove all non-digits
            digits = ''.join(filter(str.isdigit, str(zip_code)))
            
            if len(digits) == 5:
                return digits
            elif len(digits) == 9:
                return f"{digits[:5]}-{digits[5:]}"
            
            return zip_code
        
        self.df[column] = self.df[column].apply(format_zip)
        self.corrections_log.append(f"Formatted zip codes in {column}")
        
        return self.df
    
    def get_corrected_df(self) -> pd.DataFrame:
        """Get the corrected dataframe"""
        return self.df
    
    def get_corrections_log(self) -> List[str]:
        """Get log of all corrections applied"""
        return self.corrections_log
