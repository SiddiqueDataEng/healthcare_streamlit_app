"""
Synthetic Healthcare Data Generator
Generates realistic healthcare data with intentional quality issues
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from faker import Faker
import random

fake = Faker()
Faker.seed(42)
np.random.seed(42)
random.seed(42)


class HealthcareDataGenerator:
    """Generate synthetic healthcare data with realistic patterns and quality issues"""
    
    def __init__(self, n_patients=1000):
        self.n_patients = n_patients
        self.patients_df = None
        self.encounters_df = None
        self.conditions_df = None
        self.medications_df = None
        self.observations_df = None
        
    def generate_all(self):
        """Generate all healthcare datasets"""
        print("Generating synthetic healthcare data...")
        self.patients_df = self.generate_patients()
        self.encounters_df = self.generate_encounters()
        self.conditions_df = self.generate_conditions()
        self.medications_df = self.generate_medications()
        self.observations_df = self.generate_observations()
        print(f"✓ Generated data for {self.n_patients} patients")
        return self
    
    def generate_patients(self):
        """Generate patient demographic data with quality issues"""
        data = []
        
        for i in range(self.n_patients):
            # Generate base patient data
            gender = random.choice(['M', 'F', 'Male', 'Female', 'm', 'f', None])  # Inconsistent formats
            birthdate = fake.date_of_birth(minimum_age=0, maximum_age=100)
            
            # Introduce missing values (10%)
            if random.random() < 0.1:
                gender = None
            
            patient = {
                'patient_id': f'P{i:06d}',
                'first_name': fake.first_name() if random.random() > 0.05 else None,
                'last_name': fake.last_name(),
                'gender': gender,
                'birthdate': birthdate,
                'age': (datetime.now().date() - birthdate).days // 365,
                'race': random.choice(['White', 'Black', 'Asian', 'Hispanic', 'Other', 'white', None]),
                'ethnicity': random.choice(['Hispanic', 'Non-Hispanic', 'hispanic', None]),
                'state': random.choice(['CA', 'NY', 'TX', 'FL', 'IL', 'ca', None]),
                'zip_code': fake.zipcode() if random.random() > 0.08 else None,
                'phone': fake.phone_number() if random.random() > 0.15 else None,
                'email': fake.email() if random.random() > 0.20 else None,
            }
            data.append(patient)
        
        df = pd.DataFrame(data)
        
        # Introduce duplicates (2%)
        n_duplicates = int(len(df) * 0.02)
        if n_duplicates > 0:
            duplicates = df.sample(n=n_duplicates).copy()
            df = pd.concat([df, duplicates], ignore_index=True)
        
        return df
    
    def generate_encounters(self):
        """Generate encounter/visit data"""
        data = []
        encounter_id = 0
        
        for patient_id in self.patients_df['patient_id'].unique():
            # Each patient has 1-10 encounters
            n_encounters = random.randint(1, 10)
            
            for _ in range(n_encounters):
                start_date = fake.date_time_between(start_date='-2y', end_date='now')
                duration_hours = random.randint(1, 72)
                end_date = start_date + timedelta(hours=duration_hours)
                
                encounter_class = random.choice([
                    'ambulatory', 'emergency', 'inpatient', 'outpatient',
                    'AMBULATORY', 'Emergency', None  # Inconsistent formats
                ])
                
                # Generate cost with outliers
                if random.random() < 0.02:  # 2% outliers
                    cost = random.uniform(50000, 200000)
                else:
                    cost = random.uniform(100, 5000)
                
                encounter = {
                    'encounter_id': f'E{encounter_id:08d}',
                    'patient_id': patient_id,
                    'start_date': start_date,
                    'end_date': end_date if random.random() > 0.05 else None,  # Missing end dates
                    'encounter_class': encounter_class,
                    'department': random.choice(['Cardiology', 'Neurology', 'Orthopedics', 'Emergency', None]),
                    'provider_id': f'DR{random.randint(1, 50):03d}',
                    'total_cost': cost if random.random() > 0.08 else None,  # Missing costs
                    'readmitted_30d': random.choice([0, 1]) if random.random() > 0.1 else None,
                }
                data.append(encounter)
                encounter_id += 1
        
        return pd.DataFrame(data)
    
    def generate_conditions(self):
        """Generate diagnosis/condition data"""
        conditions_list = [
            ('E11', 'Type 2 Diabetes Mellitus'),
            ('I10', 'Essential Hypertension'),
            ('J44', 'Chronic Obstructive Pulmonary Disease'),
            ('I25', 'Chronic Ischemic Heart Disease'),
            ('N18', 'Chronic Kidney Disease'),
            ('E78', 'Disorders of Lipoprotein Metabolism'),
            ('F41', 'Anxiety Disorders'),
            ('M79', 'Fibromyalgia'),
            ('J45', 'Asthma'),
            ('K21', 'Gastroesophageal Reflux Disease'),
        ]
        
        data = []
        
        for encounter_id in self.encounters_df['encounter_id'].sample(frac=0.8):
            n_conditions = random.randint(1, 4)
            
            for _ in range(n_conditions):
                code, description = random.choice(conditions_list)
                
                # Introduce typos in descriptions
                if random.random() < 0.05:
                    description = description.replace('e', '3').replace('a', '@')
                
                condition = {
                    'condition_id': f'C{len(data):08d}',
                    'encounter_id': encounter_id,
                    'patient_id': self.encounters_df[self.encounters_df['encounter_id'] == encounter_id]['patient_id'].values[0],
                    'code': code if random.random() > 0.05 else None,
                    'description': description if random.random() > 0.03 else None,
                    'onset_date': fake.date_between(start_date='-5y', end_date='today'),
                    'severity': random.choice(['Mild', 'Moderate', 'Severe', 'mild', None]),
                }
                data.append(condition)
        
        return pd.DataFrame(data)
    
    def generate_medications(self):
        """Generate medication data"""
        medications_list = [
            ('197361', 'Metformin 500 MG', 25.50),
            ('314076', 'Lisinopril 10 MG', 15.00),
            ('197379', 'Insulin Glargine 100 UNT/ML', 150.00),
            ('1049502', 'Atorvastatin 20 MG', 45.00),
            ('308136', 'Aspirin 81 MG', 5.00),
            ('835829', 'Amlodipine 5 MG', 20.00),
            ('860975', 'Omeprazole 20 MG', 30.00),
            ('1049221', 'Levothyroxine 50 MCG', 18.00),
        ]
        
        data = []
        
        for encounter_id in self.encounters_df['encounter_id'].sample(frac=0.7):
            n_medications = random.randint(1, 6)
            
            for _ in range(n_medications):
                code, description, base_cost = random.choice(medications_list)
                
                # Add cost variation
                cost = base_cost * random.uniform(0.8, 1.5)
                
                # Introduce negative costs (data entry errors)
                if random.random() < 0.01:
                    cost = -cost
                
                medication = {
                    'medication_id': f'M{len(data):08d}',
                    'encounter_id': encounter_id,
                    'patient_id': self.encounters_df[self.encounters_df['encounter_id'] == encounter_id]['patient_id'].values[0],
                    'code': code if random.random() > 0.05 else None,
                    'description': description,
                    'start_date': fake.date_between(start_date='-2y', end_date='today'),
                    'end_date': fake.date_between(start_date='today', end_date='+1y') if random.random() > 0.3 else None,
                    'dosage': f'{random.choice([5, 10, 20, 50, 100])} {random.choice(["MG", "MCG", "ML"])}',
                    'frequency': random.choice(['Once daily', 'Twice daily', 'Three times daily', None]),
                    'cost': cost if random.random() > 0.1 else None,
                }
                data.append(medication)
        
        return pd.DataFrame(data)
    
    def generate_observations(self):
        """Generate vital signs and lab results"""
        data = []
        
        for encounter_id in self.encounters_df['encounter_id'].sample(frac=0.9):
            patient_id = self.encounters_df[self.encounters_df['encounter_id'] == encounter_id]['patient_id'].values[0]
            
            # Vital signs
            vitals = [
                ('Body Weight', random.uniform(50, 150), 'kg'),
                ('Body Height', random.uniform(150, 200), 'cm'),
                ('Body Mass Index', random.uniform(18, 40), 'kg/m2'),
                ('Systolic Blood Pressure', random.uniform(90, 180), 'mmHg'),
                ('Diastolic Blood Pressure', random.uniform(60, 120), 'mmHg'),
                ('Heart Rate', random.uniform(60, 120), 'bpm'),
                ('Respiratory Rate', random.uniform(12, 25), 'breaths/min'),
                ('Body Temperature', random.uniform(36.0, 39.0), 'Celsius'),
                ('Oxygen Saturation', random.uniform(90, 100), '%'),
            ]
            
            for description, value, unit in vitals:
                # Introduce outliers
                if random.random() < 0.02:
                    value = value * random.uniform(2, 5)
                
                observation = {
                    'observation_id': f'O{len(data):08d}',
                    'encounter_id': encounter_id,
                    'patient_id': patient_id,
                    'date': fake.date_time_between(start_date='-2y', end_date='now'),
                    'description': description,
                    'value': value if random.random() > 0.08 else None,
                    'unit': unit if random.random() > 0.05 else None,
                }
                data.append(observation)
        
        return pd.DataFrame(data)
    
    def save_to_csv(self, output_dir='data/raw'):
        """Save all datasets to CSV files"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        self.patients_df.to_csv(f'{output_dir}/patients.csv', index=False)
        self.encounters_df.to_csv(f'{output_dir}/encounters.csv', index=False)
        self.conditions_df.to_csv(f'{output_dir}/conditions.csv', index=False)
        self.medications_df.to_csv(f'{output_dir}/medications.csv', index=False)
        self.observations_df.to_csv(f'{output_dir}/observations.csv', index=False)
        
        print(f"✓ Data saved to {output_dir}/")
        return self


if __name__ == '__main__':
    # Generate sample data
    generator = HealthcareDataGenerator(n_patients=1000)
    generator.generate_all()
    generator.save_to_csv()
    
    print("\nData Summary:")
    print(f"Patients: {len(generator.patients_df)}")
    print(f"Encounters: {len(generator.encounters_df)}")
    print(f"Conditions: {len(generator.conditions_df)}")
    print(f"Medications: {len(generator.medications_df)}")
    print(f"Observations: {len(generator.observations_df)}")
