"""
Advanced Machine Learning Models
Ensemble methods, deep learning, and advanced algorithms
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import (
    RandomForestClassifier, GradientBoostingClassifier,
    VotingClassifier, StackingClassifier, AdaBoostClassifier
)
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score,
    roc_curve, precision_recall_curve, f1_score
)
import xgboost as xgb
from sklearn.neural_network import MLPClassifier
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdvancedHealthcareML:
    """Advanced ML models for healthcare predictions"""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.encoders = {}
        self.feature_importance = {}
        self.training_history = []
        
    def prepare_features(self, patients_df, encounters_df, conditions_df, medications_df):
        """
        Prepare advanced features for ML models
        
        Returns:
            DataFrame with engineered features
        """
        logger.info("Preparing advanced features...")
        
        # Patient-level aggregations
        patient_features = patients_df[['patient_id', 'age', 'gender']].copy()
        
        # Encode gender
        le_gender = LabelEncoder()
        patient_features['gender_encoded'] = le_gender.fit_transform(
            patient_features['gender'].fillna('Unknown')
        )
        self.encoders['gender'] = le_gender
        
        # Encounter features
        encounter_agg = encounters_df.groupby('patient_id').agg({
            'encounter_id': 'count',
            'total_cost': ['sum', 'mean', 'std'],
            'readmitted_30d': 'sum',
            'length_of_stay_days': ['mean', 'max']
        }).reset_index()
        
        encounter_agg.columns = [
            'patient_id', 'encounter_count', 'total_cost_sum', 'total_cost_mean',
            'total_cost_std', 'readmission_count', 'avg_los', 'max_los'
        ]
        
        # Condition features
        condition_agg = conditions_df.groupby('patient_id').agg({
            'condition_id': 'count'
        }).reset_index()
        condition_agg.columns = ['patient_id', 'condition_count']
        
        # Medication features
        medication_agg = medications_df.groupby('patient_id').agg({
            'medication_id': 'count',
            'cost': ['sum', 'mean']
        }).reset_index()
        medication_agg.columns = ['patient_id', 'medication_count', 'medication_cost_sum', 'medication_cost_mean']
        
        # Merge all features
        features = patient_features.merge(encounter_agg, on='patient_id', how='left')
        features = features.merge(condition_agg, on='patient_id', how='left')
        features = features.merge(medication_agg, on='patient_id', how='left')
        
        # Fill missing values
        features = features.fillna(0)
        
        # Create derived features
        features['cost_per_encounter'] = features['total_cost_sum'] / (features['encounter_count'] + 1)
        features['readmission_rate'] = features['readmission_count'] / (features['encounter_count'] + 1)
        features['polypharmacy'] = (features['medication_count'] >= 5).astype(int)
        features['high_utilizer'] = (features['encounter_count'] >= features['encounter_count'].quantile(0.75)).astype(int)
        features['chronic_condition'] = (features['condition_count'] >= 3).astype(int)
        
        # Age groups
        features['age_group'] = pd.cut(
            features['age'],
            bins=[0, 18, 35, 50, 65, 120],
            labels=[0, 1, 2, 3, 4]
        ).astype(int)
        
        logger.info(f"✓ Prepared {len(features)} samples with {len(features.columns)} features")
        return features
    
    def train_readmission_ensemble(self, X, y, test_size=0.2):
        """
        Train ensemble model for readmission prediction
        
        Uses:
        - Random Forest
        - Gradient Boosting
        - XGBoost
        - Voting Classifier
        """
        logger.info("Training readmission ensemble model...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        self.scalers['readmission'] = scaler
        
        # Define base models
        rf_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1
        )
        
        gb_model = GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
        
        xgb_model = xgb.XGBClassifier(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42,
            use_label_encoder=False,
            eval_metric='logloss'
        )
        
        # Voting classifier
        voting_model = VotingClassifier(
            estimators=[
                ('rf', rf_model),
                ('gb', gb_model),
                ('xgb', xgb_model)
            ],
            voting='soft'
        )
        
        # Train models
        logger.info("Training Random Forest...")
        rf_model.fit(X_train_scaled, y_train)
        
        logger.info("Training Gradient Boosting...")
        gb_model.fit(X_train_scaled, y_train)
        
        logger.info("Training XGBoost...")
        xgb_model.fit(X_train_scaled, y_train)
        
        logger.info("Training Voting Ensemble...")
        voting_model.fit(X_train_scaled, y_train)
        
        # Evaluate models
        models_dict = {
            'Random Forest': rf_model,
            'Gradient Boosting': gb_model,
            'XGBoost': xgb_model,
            'Voting Ensemble': voting_model
        }
        
        results = {}
        for name, model in models_dict.items():
            y_pred = model.predict(X_test_scaled)
            y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
            
            results[name] = {
                'accuracy': model.score(X_test_scaled, y_test),
                'roc_auc': roc_auc_score(y_test, y_pred_proba),
                'f1_score': f1_score(y_test, y_pred),
                'confusion_matrix': confusion_matrix(y_test, y_pred),
                'classification_report': classification_report(y_test, y_pred, output_dict=True)
            }
            
            logger.info(f"{name} - ROC-AUC: {results[name]['roc_auc']:.4f}")
        
        # Store best model
        best_model_name = max(results, key=lambda x: results[x]['roc_auc'])
        self.models['readmission_ensemble'] = models_dict[best_model_name]
        
        # Feature importance
        if hasattr(models_dict[best_model_name], 'feature_importances_'):
            self.feature_importance['readmission'] = pd.DataFrame({
                'feature': X.columns,
                'importance': models_dict[best_model_name].feature_importances_
            }).sort_values('importance', ascending=False)
        
        logger.info(f"✓ Best model: {best_model_name}")
        
        return {
            'models': models_dict,
            'results': results,
            'best_model': best_model_name,
            'X_test': X_test_scaled,
            'y_test': y_test
        }
    
    def train_cost_prediction(self, X, y, test_size=0.2):
        """Train regression model for cost prediction"""
        from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
        from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
        
        logger.info("Training cost prediction model...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        self.scalers['cost'] = scaler
        
        # Train models
        rf_reg = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
        gb_reg = GradientBoostingRegressor(n_estimators=100, random_state=42)
        xgb_reg = xgb.XGBRegressor(n_estimators=100, random_state=42)
        
        models = {
            'Random Forest': rf_reg,
            'Gradient Boosting': gb_reg,
            'XGBoost': xgb_reg
        }
        
        results = {}
        for name, model in models.items():
            model.fit(X_train_scaled, y_train)
            y_pred = model.predict(X_test_scaled)
            
            results[name] = {
                'r2_score': r2_score(y_test, y_pred),
                'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
                'mae': mean_absolute_error(y_test, y_pred)
            }
            
            logger.info(f"{name} - R²: {results[name]['r2_score']:.4f}")
        
        # Store best model
        best_model_name = max(results, key=lambda x: results[x]['r2_score'])
        self.models['cost_prediction'] = models[best_model_name]
        
        return {
            'models': models,
            'results': results,
            'best_model': best_model_name,
            'X_test': X_test_scaled,
            'y_test': y_test
        }
    
    def train_risk_stratification(self, X, y, test_size=0.2):
        """Train multi-class classification for risk stratification"""
        logger.info("Training risk stratification model...")
        
        # Convert continuous risk to categories
        y_categorical = pd.cut(y, bins=3, labels=['Low', 'Medium', 'High'])
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_categorical, test_size=test_size, random_state=42, stratify=y_categorical
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        self.scalers['risk'] = scaler
        
        # Train model
        model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test_scaled)
        accuracy = model.score(X_test_scaled, y_test)
        
        self.models['risk_stratification'] = model
        
        logger.info(f"✓ Risk stratification accuracy: {accuracy:.4f}")
        
        return {
            'model': model,
            'accuracy': accuracy,
            'X_test': X_test_scaled,
            'y_test': y_test,
            'y_pred': y_pred
        }
    
    def predict_readmission(self, X):
        """Predict readmission probability"""
        if 'readmission_ensemble' not in self.models:
            raise ValueError("Model not trained. Call train_readmission_ensemble first.")
        
        X_scaled = self.scalers['readmission'].transform(X)
        predictions = self.models['readmission_ensemble'].predict_proba(X_scaled)[:, 1]
        return predictions
    
    def predict_cost(self, X):
        """Predict healthcare cost"""
        if 'cost_prediction' not in self.models:
            raise ValueError("Model not trained. Call train_cost_prediction first.")
        
        X_scaled = self.scalers['cost'].transform(X)
        predictions = self.models['cost_prediction'].predict(X_scaled)
        return predictions
    
    def get_feature_importance(self, model_name='readmission'):
        """Get feature importance for a model"""
        return self.feature_importance.get(model_name, None)
    
    def cross_validate_model(self, X, y, model_type='classification', cv=5):
        """Perform cross-validation"""
        logger.info(f"Performing {cv}-fold cross-validation...")
        
        if model_type == 'classification':
            model = RandomForestClassifier(n_estimators=100, random_state=42)
            scoring = 'roc_auc'
        else:
            model = RandomForestRegressor(n_estimators=100, random_state=42)
            scoring = 'r2'
        
        scores = cross_val_score(model, X, y, cv=cv, scoring=scoring)
        
        logger.info(f"✓ CV scores: {scores}")
        logger.info(f"✓ Mean: {scores.mean():.4f} (+/- {scores.std() * 2:.4f})")
        
        return scores
    
    def hyperparameter_tuning(self, X, y, model_type='rf'):
        """Perform hyperparameter tuning"""
        logger.info("Performing hyperparameter tuning...")
        
        if model_type == 'rf':
            model = RandomForestClassifier(random_state=42)
            param_grid = {
                'n_estimators': [50, 100, 200],
                'max_depth': [5, 10, 15],
                'min_samples_split': [2, 5, 10]
            }
        elif model_type == 'xgb':
            model = xgb.XGBClassifier(random_state=42, use_label_encoder=False)
            param_grid = {
                'n_estimators': [50, 100, 200],
                'learning_rate': [0.01, 0.1, 0.3],
                'max_depth': [3, 5, 7]
            }
        
        grid_search = GridSearchCV(
            model, param_grid, cv=3, scoring='roc_auc', n_jobs=-1, verbose=1
        )
        grid_search.fit(X, y)
        
        logger.info(f"✓ Best parameters: {grid_search.best_params_}")
        logger.info(f"✓ Best score: {grid_search.best_score_:.4f}")
        
        return grid_search.best_estimator_, grid_search.best_params_
