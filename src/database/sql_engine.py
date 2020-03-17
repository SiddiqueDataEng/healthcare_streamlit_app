"""
SQL Database Engine
SQLite database integration with live query capabilities
"""
import sqlite3
import pandas as pd
from pathlib import Path
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HealthcareSQLEngine:
    """SQL Database Engine for healthcare data"""
    
    def __init__(self, db_path='data/healthcare.db'):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = None
        self.query_history = []
        
    def connect(self):
        """Connect to SQLite database"""
        try:
            self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            logger.info(f"✓ Connected to database: {self.db_path}")
            return True
        except Exception as e:
            logger.error(f"✗ Failed to connect to database: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from database"""
        if self.conn:
            self.conn.close()
            logger.info("✓ Disconnected from database")
    
    def create_tables(self):
        """Create database tables"""
        if not self.conn:
            self.connect()
        
        cursor = self.conn.cursor()
        
        # Patients table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                patient_id TEXT PRIMARY KEY,
                first_name TEXT,
                last_name TEXT,
                gender TEXT,
                birthdate DATE,
                age INTEGER,
                race TEXT,
                ethnicity TEXT,
                state TEXT,
                zip_code TEXT,
                phone TEXT,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Encounters table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS encounters (
                encounter_id TEXT PRIMARY KEY,
                patient_id TEXT,
                start_date TIMESTAMP,
                end_date TIMESTAMP,
                encounter_class TEXT,
                department TEXT,
                provider_id TEXT,
                total_cost REAL,
                readmitted_30d INTEGER,
                length_of_stay_days INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
            )
        """)
        
        # Conditions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conditions (
                condition_id TEXT PRIMARY KEY,
                encounter_id TEXT,
                patient_id TEXT,
                code TEXT,
                description TEXT,
                onset_date DATE,
                severity TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id),
                FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
            )
        """)
        
        # Medications table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS medications (
                medication_id TEXT PRIMARY KEY,
                encounter_id TEXT,
                patient_id TEXT,
                code TEXT,
                description TEXT,
                start_date DATE,
                end_date DATE,
                dosage TEXT,
                frequency TEXT,
                cost REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id),
                FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
            )
        """)
        
        # Observations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS observations (
                observation_id TEXT PRIMARY KEY,
                encounter_id TEXT,
                patient_id TEXT,
                date TIMESTAMP,
                description TEXT,
                value REAL,
                unit TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id),
                FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
            )
        """)
        
        # Create indexes for better query performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_patient_id ON encounters(patient_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_encounter_date ON encounters(start_date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_condition_patient ON conditions(patient_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_medication_patient ON medications(patient_id)")
        
        self.conn.commit()
        logger.info("✓ Database tables created successfully")
    
    def load_data_from_csv(self, csv_dir='data/raw'):
        """Load data from CSV files into database"""
        csv_path = Path(csv_dir)
        
        tables = {
            'patients': 'patients.csv',
            'encounters': 'encounters.csv',
            'conditions': 'conditions.csv',
            'medications': 'medications.csv',
            'observations': 'observations.csv'
        }
        
        for table_name, csv_file in tables.items():
            file_path = csv_path / csv_file
            
            if file_path.exists():
                try:
                    df = pd.read_csv(file_path)
                    df.to_sql(table_name, self.conn, if_exists='replace', index=False)
                    logger.info(f"✓ Loaded {len(df)} records into {table_name}")
                except Exception as e:
                    logger.error(f"✗ Failed to load {table_name}: {e}")
    
    def execute_query(self, query, params=None):
        """
        Execute SQL query and return results
        
        Args:
            query: SQL query string
            params: Query parameters (optional)
        
        Returns:
            DataFrame with query results
        """
        if not self.conn:
            self.connect()
        
        try:
            start_time = datetime.now()
            
            if params:
                df = pd.read_sql_query(query, self.conn, params=params)
            else:
                df = pd.read_sql_query(query, self.conn)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # Log query
            self.query_history.append({
                'timestamp': datetime.now(),
                'query': query,
                'rows_returned': len(df),
                'execution_time': execution_time,
                'status': 'success'
            })
            
            logger.info(f"✓ Query executed successfully ({execution_time:.2f}s, {len(df)} rows)")
            return df
            
        except Exception as e:
            logger.error(f"✗ Query failed: {e}")
            self.query_history.append({
                'timestamp': datetime.now(),
                'query': query,
                'error': str(e),
                'status': 'failed'
            })
            return None
    
    def get_table_info(self, table_name):
        """Get information about a table"""
        query = f"PRAGMA table_info({table_name})"
        return self.execute_query(query)
    
    def get_table_count(self, table_name):
        """Get row count for a table"""
        query = f"SELECT COUNT(*) as count FROM {table_name}"
        result = self.execute_query(query)
        return result['count'].iloc[0] if result is not None else 0
    
    def get_all_tables(self):
        """Get list of all tables"""
        query = "SELECT name FROM sqlite_master WHERE type='table'"
        result = self.execute_query(query)
        return result['name'].tolist() if result is not None else []
    
    def get_query_history(self):
        """Get query execution history"""
        return pd.DataFrame(self.query_history)
    
    # Pre-built analytical queries
    
    def get_patient_summary(self, patient_id):
        """Get comprehensive patient summary"""
        query = """
            SELECT 
                p.*,
                COUNT(DISTINCT e.encounter_id) as total_encounters,
                COUNT(DISTINCT c.condition_id) as total_conditions,
                COUNT(DISTINCT m.medication_id) as total_medications,
                SUM(e.total_cost) as total_healthcare_cost,
                AVG(e.total_cost) as avg_encounter_cost
            FROM patients p
            LEFT JOIN encounters e ON p.patient_id = e.patient_id
            LEFT JOIN conditions c ON p.patient_id = c.patient_id
            LEFT JOIN medications m ON p.patient_id = m.patient_id
            WHERE p.patient_id = ?
            GROUP BY p.patient_id
        """
        return self.execute_query(query, params=(patient_id,))
    
    def get_high_cost_patients(self, limit=10):
        """Get top high-cost patients"""
        query = f"""
            SELECT 
                p.patient_id,
                p.first_name || ' ' || p.last_name as patient_name,
                p.age,
                p.gender,
                COUNT(DISTINCT e.encounter_id) as encounter_count,
                SUM(e.total_cost) as total_cost,
                AVG(e.total_cost) as avg_cost_per_encounter
            FROM patients p
            JOIN encounters e ON p.patient_id = e.patient_id
            GROUP BY p.patient_id
            ORDER BY total_cost DESC
            LIMIT {limit}
        """
        return self.execute_query(query)
    
    def get_readmission_analysis(self):
        """Analyze readmission patterns"""
        query = """
            SELECT 
                encounter_class,
                COUNT(*) as total_encounters,
                SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) as readmissions,
                ROUND(100.0 * SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) as readmission_rate
            FROM encounters
            WHERE readmitted_30d IS NOT NULL
            GROUP BY encounter_class
            ORDER BY readmission_rate DESC
        """
        return self.execute_query(query)
    
    def get_condition_prevalence(self, limit=10):
        """Get most common conditions"""
        query = f"""
            SELECT 
                description,
                COUNT(*) as patient_count,
                ROUND(100.0 * COUNT(*) / (SELECT COUNT(DISTINCT patient_id) FROM patients), 2) as prevalence_rate
            FROM conditions
            WHERE description IS NOT NULL
            GROUP BY description
            ORDER BY patient_count DESC
            LIMIT {limit}
        """
        return self.execute_query(query)
    
    def get_medication_usage(self, limit=10):
        """Get most prescribed medications"""
        query = f"""
            SELECT 
                description,
                COUNT(*) as prescription_count,
                COUNT(DISTINCT patient_id) as unique_patients,
                AVG(cost) as avg_cost
            FROM medications
            WHERE description IS NOT NULL
            GROUP BY description
            ORDER BY prescription_count DESC
            LIMIT {limit}
        """
        return self.execute_query(query)
    
    def get_cost_trends_by_month(self):
        """Get cost trends over time"""
        query = """
            SELECT 
                strftime('%Y-%m', start_date) as month,
                COUNT(*) as encounter_count,
                SUM(total_cost) as total_cost,
                AVG(total_cost) as avg_cost
            FROM encounters
            WHERE start_date IS NOT NULL AND total_cost IS NOT NULL
            GROUP BY month
            ORDER BY month
        """
        return self.execute_query(query)
    
    def get_patient_cohort_analysis(self, age_min, age_max):
        """Analyze patient cohort by age range"""
        query = """
            SELECT 
                p.gender,
                COUNT(DISTINCT p.patient_id) as patient_count,
                AVG(e.total_cost) as avg_cost,
                COUNT(DISTINCT e.encounter_id) as total_encounters,
                SUM(CASE WHEN e.readmitted_30d = 1 THEN 1 ELSE 0 END) as readmissions
            FROM patients p
            LEFT JOIN encounters e ON p.patient_id = e.patient_id
            WHERE p.age BETWEEN ? AND ?
            GROUP BY p.gender
        """
        return self.execute_query(query, params=(age_min, age_max))
    
    def get_department_performance(self):
        """Analyze performance by department"""
        query = """
            SELECT 
                department,
                COUNT(*) as encounter_count,
                AVG(total_cost) as avg_cost,
                AVG(length_of_stay_days) as avg_los,
                SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) as readmissions
            FROM encounters
            WHERE department IS NOT NULL
            GROUP BY department
            ORDER BY encounter_count DESC
        """
        return self.execute_query(query)
    
    def get_comorbidity_analysis(self):
        """Analyze common comorbidities"""
        query = """
            SELECT 
                c1.description as condition_1,
                c2.description as condition_2,
                COUNT(DISTINCT c1.patient_id) as patient_count
            FROM conditions c1
            JOIN conditions c2 ON c1.patient_id = c2.patient_id AND c1.condition_id < c2.condition_id
            WHERE c1.description IS NOT NULL AND c2.description IS NOT NULL
            GROUP BY c1.description, c2.description
            HAVING patient_count > 5
            ORDER BY patient_count DESC
            LIMIT 20
        """
        return self.execute_query(query)


# Singleton instance
_sql_engine = None

def get_sql_engine():
    """Get or create SQL engine instance"""
    global _sql_engine
    if _sql_engine is None:
        _sql_engine = HealthcareSQLEngine()
        _sql_engine.connect()
        _sql_engine.create_tables()
    return _sql_engine
