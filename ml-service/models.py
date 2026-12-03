import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from sklearn.preprocessing import LabelEncoder
import xgboost as xgb
import joblib
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv
import json
from datetime import datetime

load_dotenv()

class FatiguePredictor:
    def __init__(self):
        self.model_version = f"v1.0-{datetime.now().strftime('%Y%m%d')}"
        self.models_dir = Path('models')
        self.models_dir.mkdir(exist_ok=True)
        self.xgb_model = None
        self.rf_model = None
        self.feature_names = []
        self.label_encoder = LabelEncoder()
        self.load_models()
    
    def get_db_connection(self):
        return psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=os.getenv('DB_PORT', '5432'),
            database=os.getenv('DB_NAME', 'scfdip'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'postgres')
        )
    
    def load_models(self):
        """Load pre-trained models if they exist"""
        xgb_path = self.models_dir / 'xgb_model.pkl'
        rf_path = self.models_dir / 'rf_model.pkl'
        encoder_path = self.models_dir / 'label_encoder.pkl'
        
        if xgb_path.exists():
            self.xgb_model = joblib.load(xgb_path)
        if rf_path.exists():
            self.rf_model = joblib.load(rf_path)
        if encoder_path.exists():
            self.label_encoder = joblib.load(encoder_path)
    
    def prepare_data(self):
        """Prepare training data from database"""
        conn = self.get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Get derived features with labels
        cursor.execute("""
            SELECT 
                df.*,
                p.state as label
            FROM derived_features df
            LEFT JOIN predictions p 
                ON df.user_id = p.user_id 
                AND p.timestamp BETWEEN df.window_start AND df.window_end
            WHERE df.features IS NOT NULL
            ORDER BY df.window_start DESC
            LIMIT 10000
        """)
        
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        
        if len(rows) < 100:
            # Generate synthetic labels if not enough data
            return self._generate_synthetic_training_data()
        
        df = pd.DataFrame(rows)
        
        # Extract features from JSONB
        features_list = []
        labels = []
        
        for _, row in df.iterrows():
            if row['features']:
                if isinstance(row['features'], str):
                    features_dict = json.loads(row['features'])
                else:
                    features_dict = row['features']
                
                # Create feature vector
                feature_vector = self._extract_feature_vector(features_dict)
                features_list.append(feature_vector)
                
                # Label (generate if missing)
                if row['label']:
                    labels.append(row['label'])
                else:
                    labels.append(self._generate_label(features_dict))
        
        X = pd.DataFrame(features_list)
        y = pd.Series(labels)
        
        # Store feature names
        self.feature_names = list(X.columns)
        
        return X, y
    
    def _extract_feature_vector(self, features_dict):
        """Extract feature vector from features dictionary"""
        # Define all possible features
        all_features = [
            '5min_switch_rate', '5min_avg_scroll_speed', '5min_session_length', 
            '5min_idle_ratio', '5min_click_delay_avg',
            '30min_switch_rate', '30min_avg_scroll_speed', '30min_session_length',
            '30min_idle_ratio', '30min_click_delay_avg',
            '1hour_switch_rate', '1hour_avg_scroll_speed', '1hour_session_length',
            '1hour_idle_ratio', '1hour_click_delay_avg',
            'lag_1h_switch_rate', 'lag_1h_avg_scroll',
            'lag_2h_switch_rate', 'lag_2h_avg_scroll',
            'lag_3h_switch_rate', 'lag_3h_avg_scroll',
            'current_session_length', 'total_apps_used', 'avg_action_duration',
            'hour_of_day', 'night_usage', 'is_weekend'
        ]
        
        vector = {}
        for feat in all_features:
            vector[feat] = features_dict.get(feat, 0.0)
        
        return vector
    
    def _generate_label(self, features):
        """Generate label based on rule-based logic"""
        # Rule-based labeling
        switch_rate = features.get('1hour_switch_rate', 0)
        session_length = features.get('1hour_session_length', 0)
        night_usage = features.get('night_usage', 0)
        scroll_speed = features.get('1hour_avg_scroll_speed', 0)
        click_delay = features.get('1hour_click_delay_avg', 0)
        
        # Decision fatigue: high switching + long session + night
        if switch_rate > 3 and session_length > 3600 and night_usage:
            return 'DECISION_FATIGUE'
        
        # Moderate fatigue: high switching or long session
        if switch_rate > 2 or session_length > 1800:
            return 'MODERATE_FATIGUE'
        
        # Alert: unusual patterns
        if click_delay > 1000 or scroll_speed < 0.5:
            return 'ALERT'
        
        return 'NORMAL'
    
    def _generate_synthetic_training_data(self, n_samples=1000):
        """Generate synthetic training data"""
        np.random.seed(42)
        
        features_list = []
        labels = []
        
        for _ in range(n_samples):
            # Generate random features
            features = {
                '5min_switch_rate': np.random.uniform(0, 5),
                '5min_avg_scroll_speed': np.random.uniform(0.1, 3.0),
                '5min_session_length': np.random.randint(0, 600),
                '5min_idle_ratio': np.random.uniform(0, 0.5),
                '5min_click_delay_avg': np.random.randint(100, 2000),
                '30min_switch_rate': np.random.uniform(0, 4),
                '30min_avg_scroll_speed': np.random.uniform(0.1, 2.5),
                '30min_session_length': np.random.randint(0, 1800),
                '30min_idle_ratio': np.random.uniform(0, 0.4),
                '30min_click_delay_avg': np.random.randint(100, 1500),
                '1hour_switch_rate': np.random.uniform(0, 3),
                '1hour_avg_scroll_speed': np.random.uniform(0.1, 2.0),
                '1hour_session_length': np.random.randint(0, 3600),
                '1hour_idle_ratio': np.random.uniform(0, 0.3),
                '1hour_click_delay_avg': np.random.randint(100, 1200),
                'lag_1h_switch_rate': np.random.uniform(0, 3),
                'lag_1h_avg_scroll': np.random.uniform(0.1, 2.0),
                'lag_2h_switch_rate': np.random.uniform(0, 2.5),
                'lag_2h_avg_scroll': np.random.uniform(0.1, 1.8),
                'lag_3h_switch_rate': np.random.uniform(0, 2),
                'lag_3h_avg_scroll': np.random.uniform(0.1, 1.5),
                'current_session_length': np.random.randint(0, 3600),
                'total_apps_used': np.random.randint(1, 10),
                'avg_action_duration': np.random.randint(5, 120),
                'hour_of_day': np.random.randint(0, 24),
                'night_usage': np.random.choice([0, 1], p=[0.7, 0.3]),
                'is_weekend': np.random.choice([0, 1], p=[0.7, 0.3]),
            }
            
            label = self._generate_label(features)
            
            features_list.append(self._extract_feature_vector(features))
            labels.append(label)
        
        X = pd.DataFrame(features_list)
        y = pd.Series(labels)
        self.feature_names = list(X.columns)
        
        return X, y
    
    def train_model(self):
        """Train XGBoost and Random Forest models"""
        print("📊 Preparing training data...")
        X, y = self.prepare_data()
        
        print(f"✅ Prepared {len(X)} samples with {len(X.columns)} features")
        
        # Encode string labels to numeric
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
        )
        
        # Train XGBoost
        print("🌲 Training XGBoost model...")
        self.xgb_model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42,
            eval_metric='mlogloss'
        )
        self.xgb_model.fit(X_train, y_train)
        
        # Train Random Forest
        print("🌳 Training Random Forest model...")
        self.rf_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.rf_model.fit(X_train, y_train)
        
        # Evaluate
        xgb_pred = self.xgb_model.predict(X_test)
        rf_pred = self.rf_model.predict(X_test)
        
        # Ensemble prediction (voting)
        ensemble_pred = []
        for i in range(len(X_test)):
            votes = [xgb_pred[i], rf_pred[i]]
            ensemble_pred.append(max(set(votes), key=votes.count))
        
        # Decode predictions back to string labels for metrics
        y_test_decoded = self.label_encoder.inverse_transform(y_test)
        ensemble_pred_decoded = self.label_encoder.inverse_transform(ensemble_pred)
        
        # Metrics
        accuracy = accuracy_score(y_test_decoded, ensemble_pred_decoded)
        precision = precision_score(y_test_decoded, ensemble_pred_decoded, average='weighted', zero_division=0)
        recall = recall_score(y_test_decoded, ensemble_pred_decoded, average='weighted', zero_division=0)
        f1 = f1_score(y_test_decoded, ensemble_pred_decoded, average='weighted', zero_division=0)
        
        print(f"\n📈 Model Performance:")
        print(f"   Accuracy: {accuracy:.2%}")
        print(f"   Precision: {precision:.2%}")
        print(f"   Recall: {recall:.2%}")
        print(f"   F1 Score: {f1:.2%}")
        
        # Save models and label encoder
        joblib.dump(self.xgb_model, self.models_dir / 'xgb_model.pkl')
        joblib.dump(self.rf_model, self.models_dir / 'rf_model.pkl')
        joblib.dump(self.label_encoder, self.models_dir / 'label_encoder.pkl')
        
        print("✅ Models saved")
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1
        }
    
    def predict(self, features):
        """Make prediction using ensemble"""
        if self.xgb_model is None or self.rf_model is None:
            # Train if models don't exist
            self.train_model()
        
        # Extract feature vector
        feature_vector = self._extract_feature_vector(features)
        X = pd.DataFrame([feature_vector])
        
        # Ensure same feature order
        X = X.reindex(columns=self.feature_names, fill_value=0)
        
        # Get predictions (numeric)
        xgb_pred_encoded = self.xgb_model.predict(X)[0]
        rf_pred_encoded = self.rf_model.predict(X)[0]
        
        # Get probabilities
        xgb_proba = self.xgb_model.predict_proba(X)[0]
        rf_proba = self.rf_model.predict_proba(X)[0]
        
        # Decode predictions to string labels
        xgb_pred = self.label_encoder.inverse_transform([xgb_pred_encoded])[0]
        rf_pred = self.label_encoder.inverse_transform([rf_pred_encoded])[0]
        
        # Ensemble voting
        if xgb_pred == rf_pred:
            state = xgb_pred
            confidence = (xgb_proba.max() + rf_proba.max()) / 2
        else:
            # Use XGBoost as primary (better performance)
            state = xgb_pred
            confidence = xgb_proba.max()
        
        # Get top factors
        top_factors = self._get_top_factors(features)
        
        return {
            'state': state,
            'confidence': float(confidence),
            'top_factors': top_factors,
            'xgb_prediction': xgb_pred,
            'rf_prediction': rf_pred
        }
    
    def _get_top_factors(self, features):
        """Identify top contributing factors"""
        factors = []
        
        switch_rate = features.get('1hour_switch_rate', 0)
        session_length = features.get('1hour_session_length', 0)
        night_usage = features.get('night_usage', 0)
        click_delay = features.get('1hour_click_delay_avg', 0)
        scroll_speed = features.get('1hour_avg_scroll_speed', 0)
        
        if switch_rate > 2:
            factors.append('high_switch_rate')
        if session_length > 1800:
            factors.append('long_session')
        if night_usage:
            factors.append('night_usage')
        if click_delay > 800:
            factors.append('high_click_delay')
        if scroll_speed < 1.0:
            factors.append('low_scroll_speed')
        
        return factors[:3]  # Top 3 factors
    
    def get_feature_importance(self):
        """Get feature importance from Random Forest"""
        if self.rf_model is None:
            return {}
        
        importances = self.rf_model.feature_importances_
        feature_importance = dict(zip(self.feature_names, importances))
        
        # Sort by importance
        sorted_importance = sorted(
            feature_importance.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return {
            'top_features': sorted_importance[:10],
            'all_features': feature_importance
        }
    
    def get_metrics(self):
        """Get model performance metrics"""
        X, y = self.prepare_data()
        
        # Encode labels
        if not hasattr(self.label_encoder, 'classes_') or len(self.label_encoder.classes_) == 0:
            y_encoded = self.label_encoder.fit_transform(y)
        else:
            y_encoded = self.label_encoder.transform(y)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
        )
        
        if self.xgb_model is None:
            self.train_model()
        
        pred_encoded = self.xgb_model.predict(X_test)
        
        # Decode for metrics
        y_test_decoded = self.label_encoder.inverse_transform(y_test)
        pred_decoded = self.label_encoder.inverse_transform(pred_encoded)
        
        return {
            'accuracy': float(accuracy_score(y_test_decoded, pred_decoded)),
            'precision': float(precision_score(y_test_decoded, pred_decoded, average='weighted', zero_division=0)),
            'recall': float(recall_score(y_test_decoded, pred_decoded, average='weighted', zero_division=0)),
            'f1_score': float(f1_score(y_test_decoded, pred_decoded, average='weighted', zero_division=0)),
            'feature_importance': self.get_feature_importance()
        }

