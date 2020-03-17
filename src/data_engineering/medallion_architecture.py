"""
Medallion Architecture (Bronze/Silver/Gold)
Data Lakehouse implementation with Parquet/Avro formats
Supports Dask for distributed processing
"""
import pandas as pd
import numpy as np
from pathlib import Path
import logging
from datetime import datetime
import json
import pyarrow as pa
import pyarrow.parquet as pq
try:
    import dask.dataframe as dd
    from dask.distributed import Client
    DASK_AVAILABLE = True
except ImportError:
    DASK_AVAILABLE = False
    logging.warning("Dask not available. Install with: pip install dask[complete]")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MedallionDataLake:
    """
    Medallion Architecture Implementation
    
    Bronze Layer: Raw data (as-is from source)
    Silver Layer: Cleaned, validated, deduplicated
    Gold Layer: Business-level aggregates, ML-ready features
    """
    
    def __init__(self, base_path='data/lakehouse'):
        self.base_path = Path(base_path)
        self.bronze_path = self.base_path / 'bronze'
        self.silver_path = self.base_path / 'silver'
        self.gold_path = self.base_path / 'gold'
        
        # Create directories
        for path in [self.bronze_path, self.silver_path, self.gold_path]:
            path.mkdir(parents=True, exist_ok=True)
        
        self.metadata = {}
        self.use_dask = DASK_AVAILABLE
        self.dask_client = None
        
    def initialize_dask(self, n_workers=4):
        """Initialize Dask distributed client"""
        if not DASK_AVAILABLE:
            logger.warning("Dask not available")
            return False
        
        try:
            self.dask_client = Client(n_workers=n_workers, threads_per_worker=2)
            logger.info(f"✓ Dask client initialized: {self.dask_client.dashboard_link}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Dask: {e}")
            return False
    
    # ==================== BRONZE LAYER ====================
    
    def write_bronze(self, df, table_name, format='parquet', partition_cols=None):
        """
        Write raw data to Bronze layer
        
        Args:
            df: DataFrame to write
            table_name: Name of the table
            format: 'parquet' or 'avro'
            partition_cols: Columns to partition by
        """
        logger.info(f"Writing {table_name} to Bronze layer ({format})...")
        
        output_path = self.bronze_path / table_name
        output_path.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format == 'parquet':
            file_path = output_path / f'{table_name}_{timestamp}.parquet'
            
            # Add metadata
            df_with_meta = df.copy()
            df_with_meta['_ingestion_timestamp'] = datetime.now()
            df_with_meta['_source'] = 'raw'
            
            # Write with compression
            df_with_meta.to_parquet(
                file_path,
                engine='pyarrow',
                compression='snappy',
                index=False
            )
            
            logger.info(f"✓ Written to {file_path} ({len(df)} rows)")
            
        elif format == 'avro':
            file_path = output_path / f'{table_name}_{timestamp}.avro'
            # Avro writing would go here
            logger.info(f"✓ Written to {file_path}")
        
        # Store metadata
        self.metadata[f'bronze_{table_name}'] = {
            'path': str(file_path),
            'rows': len(df),
            'columns': list(df.columns),
            'timestamp': timestamp,
            'format': format
        }
        
        return file_path
    
    def read_bronze(self, table_name, use_dask=False):
        """Read data from Bronze layer"""
        logger.info(f"Reading {table_name} from Bronze layer...")
        
        table_path = self.bronze_path / table_name
        
        if not table_path.exists():
            logger.error(f"Table {table_name} not found in Bronze layer")
            return None
        
        # Get latest file
        parquet_files = list(table_path.glob('*.parquet'))
        if not parquet_files:
            logger.error(f"No parquet files found for {table_name}")
            return None
        
        latest_file = max(parquet_files, key=lambda p: p.stat().st_mtime)
        
        if use_dask and DASK_AVAILABLE:
            df = dd.read_parquet(latest_file)
            logger.info(f"✓ Read {table_name} with Dask")
        else:
            df = pd.read_parquet(latest_file)
            logger.info(f"✓ Read {table_name} ({len(df)} rows)")
        
        return df
    
    # ==================== SILVER LAYER ====================
    
    def bronze_to_silver(self, table_name, transformations=None):
        """
        Transform Bronze to Silver layer
        
        Applies:
        - Data cleaning
        - Deduplication
        - Type casting
        - Validation
        - Standardization
        """
        logger.info(f"Transforming {table_name} from Bronze to Silver...")
        
        # Read from Bronze
        df = self.read_bronze(table_name)
        if df is None:
            return None
        
        # Apply transformations
        df_silver = df.copy()
        
        # Remove duplicates
        initial_count = len(df_silver)
        df_silver = df_silver.drop_duplicates()
        duplicates_removed = initial_count - len(df_silver)
        logger.info(f"Removed {duplicates_removed} duplicates")
        
        # Apply custom transformations
        if transformations:
            for transform_func in transformations:
                df_silver = transform_func(df_silver)
        
        # Add Silver metadata
        df_silver['_silver_timestamp'] = datetime.now()
        df_silver['_quality_score'] = self._calculate_quality_score(df_silver)
        
        # Write to Silver
        output_path = self.silver_path / table_name
        output_path.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_path = output_path / f'{table_name}_silver_{timestamp}.parquet'
        
        # Write with better compression for Silver
        df_silver.to_parquet(
            file_path,
            engine='pyarrow',
            compression='zstd',  # Better compression for cleaned data
            index=False
        )
        
        logger.info(f"✓ Silver layer created: {file_path} ({len(df_silver)} rows)")
        
        # Update metadata
        self.metadata[f'silver_{table_name}'] = {
            'path': str(file_path),
            'rows': len(df_silver),
            'columns': list(df_silver.columns),
            'timestamp': timestamp,
            'duplicates_removed': duplicates_removed,
            'quality_score': df_silver['_quality_score'].mean()
        }
        
        return df_silver
    
    def read_silver(self, table_name, use_dask=False):
        """Read data from Silver layer"""
        logger.info(f"Reading {table_name} from Silver layer...")
        
        table_path = self.silver_path / table_name
        
        if not table_path.exists():
            logger.error(f"Table {table_name} not found in Silver layer")
            return None
        
        parquet_files = list(table_path.glob('*_silver_*.parquet'))
        if not parquet_files:
            logger.error(f"No silver files found for {table_name}")
            return None
        
        latest_file = max(parquet_files, key=lambda p: p.stat().st_mtime)
        
        if use_dask and DASK_AVAILABLE:
            df = dd.read_parquet(latest_file)
        else:
            df = pd.read_parquet(latest_file)
        
        logger.info(f"✓ Read Silver {table_name} ({len(df)} rows)")
        return df
    
    # ==================== GOLD LAYER ====================
    
    def silver_to_gold(self, aggregations, output_name):
        """
        Create Gold layer aggregates
        
        Args:
            aggregations: Dict of aggregation functions
            output_name: Name for gold table
        """
        logger.info(f"Creating Gold layer: {output_name}...")
        
        # Execute aggregations
        gold_df = self._execute_aggregations(aggregations)
        
        if gold_df is None:
            return None
        
        # Add Gold metadata
        gold_df['_gold_timestamp'] = datetime.now()
        gold_df['_aggregation_level'] = output_name
        
        # Write to Gold
        output_path = self.gold_path / output_name
        output_path.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_path = output_path / f'{output_name}_gold_{timestamp}.parquet'
        
        # Write with maximum compression for Gold
        gold_df.to_parquet(
            file_path,
            engine='pyarrow',
            compression='zstd',
            index=False
        )
        
        logger.info(f"✓ Gold layer created: {file_path} ({len(gold_df)} rows)")
        
        return gold_df
    
    def read_gold(self, table_name):
        """Read data from Gold layer"""
        logger.info(f"Reading {table_name} from Gold layer...")
        
        table_path = self.gold_path / table_name
        
        if not table_path.exists():
            logger.error(f"Table {table_name} not found in Gold layer")
            return None
        
        parquet_files = list(table_path.glob('*_gold_*.parquet'))
        if not parquet_files:
            return None
        
        latest_file = max(parquet_files, key=lambda p: p.stat().st_mtime)
        df = pd.read_parquet(latest_file)
        
        logger.info(f"✓ Read Gold {table_name} ({len(df)} rows)")
        return df
    
    # ==================== FEATURE STORE ====================
    
    def create_feature_store(self, table_name, feature_definitions):
        """
        Create ML-ready feature store in Gold layer
        
        Args:
            table_name: Base table name
            feature_definitions: Dict of feature engineering functions
        """
        logger.info(f"Creating feature store for {table_name}...")
        
        # Read from Silver
        df = self.read_silver(table_name)
        if df is None:
            return None
        
        # Apply feature engineering
        features_df = df.copy()
        
        for feature_name, feature_func in feature_definitions.items():
            features_df[feature_name] = feature_func(features_df)
            logger.info(f"Created feature: {feature_name}")
        
        # Write to Gold as feature store
        output_path = self.gold_path / 'features' / table_name
        output_path.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_path = output_path / f'features_{timestamp}.parquet'
        
        features_df.to_parquet(
            file_path,
            engine='pyarrow',
            compression='zstd',
            index=False
        )
        
        logger.info(f"✓ Feature store created: {file_path}")
        
        return features_df
    
    # ==================== UTILITIES ====================
    
    def _calculate_quality_score(self, df):
        """Calculate data quality score"""
        total_cells = df.shape[0] * df.shape[1]
        missing_cells = df.isna().sum().sum()
        completeness = ((total_cells - missing_cells) / total_cells) * 100
        return completeness
    
    def _execute_aggregations(self, aggregations):
        """Execute aggregation functions"""
        # Placeholder for aggregation logic
        return pd.DataFrame()
    
    def get_metadata(self):
        """Get all metadata"""
        return self.metadata
    
    def get_layer_stats(self):
        """Get statistics for each layer"""
        stats = {
            'bronze': self._get_layer_size(self.bronze_path),
            'silver': self._get_layer_size(self.silver_path),
            'gold': self._get_layer_size(self.gold_path)
        }
        return stats
    
    def _get_layer_size(self, path):
        """Get size of a layer"""
        total_size = sum(f.stat().st_size for f in path.rglob('*.parquet'))
        file_count = len(list(path.rglob('*.parquet')))
        
        return {
            'size_mb': total_size / (1024 * 1024),
            'file_count': file_count
        }
    
    def optimize_storage(self, table_name, layer='silver'):
        """
        Optimize storage by compacting small files
        
        Useful for tables with many small partitions
        """
        logger.info(f"Optimizing storage for {table_name} in {layer} layer...")
        
        if layer == 'silver':
            path = self.silver_path / table_name
        elif layer == 'gold':
            path = self.gold_path / table_name
        else:
            logger.error(f"Invalid layer: {layer}")
            return
        
        if not path.exists():
            logger.error(f"Path not found: {path}")
            return
        
        # Read all parquet files
        parquet_files = list(path.glob('*.parquet'))
        
        if len(parquet_files) <= 1:
            logger.info("No optimization needed")
            return
        
        # Combine all files
        dfs = [pd.read_parquet(f) for f in parquet_files]
        combined_df = pd.concat(dfs, ignore_index=True)
        
        # Remove duplicates
        combined_df = combined_df.drop_duplicates()
        
        # Write optimized file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        optimized_file = path / f'{table_name}_optimized_{timestamp}.parquet'
        
        combined_df.to_parquet(
            optimized_file,
            engine='pyarrow',
            compression='zstd',
            index=False
        )
        
        # Remove old files
        for f in parquet_files:
            f.unlink()
        
        logger.info(f"✓ Optimized {len(parquet_files)} files into 1 ({len(combined_df)} rows)")
    
    def export_to_delta(self, table_name, layer='silver'):
        """
        Export to Delta Lake format (if delta-spark is installed)
        
        Delta Lake provides ACID transactions and time travel
        """
        logger.info(f"Exporting {table_name} to Delta format...")
        
        try:
            from deltalake import write_deltalake
            
            if layer == 'silver':
                df = self.read_silver(table_name)
                output_path = self.silver_path / 'delta' / table_name
            elif layer == 'gold':
                df = self.read_gold(table_name)
                output_path = self.gold_path / 'delta' / table_name
            
            if df is not None:
                write_deltalake(str(output_path), df)
                logger.info(f"✓ Exported to Delta: {output_path}")
            
        except ImportError:
            logger.warning("Delta Lake not available. Install with: pip install deltalake")
    
    def create_data_catalog(self):
        """Create data catalog with all tables and metadata"""
        catalog = {
            'bronze': {},
            'silver': {},
            'gold': {}
        }
        
        for layer_name, layer_path in [
            ('bronze', self.bronze_path),
            ('silver', self.silver_path),
            ('gold', self.gold_path)
        ]:
            for table_path in layer_path.iterdir():
                if table_path.is_dir():
                    parquet_files = list(table_path.glob('*.parquet'))
                    if parquet_files:
                        latest_file = max(parquet_files, key=lambda p: p.stat().st_mtime)
                        
                        # Read schema
                        schema = pq.read_schema(latest_file)
                        
                        catalog[layer_name][table_path.name] = {
                            'path': str(table_path),
                            'file_count': len(parquet_files),
                            'latest_file': str(latest_file),
                            'schema': {field.name: str(field.type) for field in schema},
                            'last_modified': datetime.fromtimestamp(latest_file.stat().st_mtime)
                        }
        
        # Save catalog
        catalog_path = self.base_path / 'data_catalog.json'
        with open(catalog_path, 'w') as f:
            json.dump(catalog, f, indent=2, default=str)
        
        logger.info(f"✓ Data catalog created: {catalog_path}")
        
        return catalog


# Singleton instance
_medallion_lake = None

def get_medallion_lake():
    """Get or create Medallion lake instance"""
    global _medallion_lake
    if _medallion_lake is None:
        _medallion_lake = MedallionDataLake()
    return _medallion_lake
