from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import joblib
from pathlib import Path

from feature_engineering import FeatureEngineer
from models import FatiguePredictor
from data_generator import generate_synthetic_data

load_dotenv()

app = Flask(__name__)
CORS(app)

# Database connection
def get_db_connection():
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5432'),
        database=os.getenv('DB_NAME', 'scfdip'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'postgres')
    )

# Initialize models
models_dir = Path('models')
models_dir.mkdir(exist_ok=True)

feature_engineer = FeatureEngineer()
predictor = FatiguePredictor()

# Check if models exist, if not train them
model_path = models_dir / 'xgb_model.pkl'
if not model_path.exists():
    print("⚠️  No trained model found. Training initial model...")
    # Generate synthetic data and train
    generate_synthetic_data(num_users=10, days=30)
    predictor.train_model()
    print("✅ Initial model trained")

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'ml-service'})

@app.route('/api/process-activity', methods=['POST'])
def process_activity():
    try:
        data = request.json
        user_id = data.get('user_id')
        activity = data.get('activity')
        
        if not user_id or not activity:
            return jsonify({'error': 'Missing user_id or activity'}), 400
        
        # Extract features for this activity
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Get recent activities for feature engineering
        cursor.execute("""
            SELECT * FROM user_activity_logs 
            WHERE user_id = %s 
            ORDER BY timestamp DESC 
            LIMIT 1000
        """, (user_id,))
        
        activities = cursor.fetchall()
        
        if len(activities) < 5:
            cursor.close()
            conn.close()
            return jsonify({'message': 'Insufficient data for prediction'}), 200
        
        # Convert to DataFrame
        df = pd.DataFrame(activities)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Engineer features
        features = feature_engineer.engineer_features(df, user_id)
        
        # Make prediction
        prediction = predictor.predict(features)
        
        # Store prediction in database only if state changed or heartbeat reached
        # Check last prediction
        cursor.execute("SELECT state, timestamp, NOW() as current_db_time FROM predictions WHERE user_id = %s ORDER BY timestamp DESC LIMIT 1", (user_id,))
        last_prediction = cursor.fetchone()
        
        should_store = True
        if last_prediction:
            last_state = last_prediction['state']
            last_time = last_prediction['timestamp']
            current_db_time = last_prediction['current_db_time']
            
            # Ensure naive datetimes for comparison
            if last_time.tzinfo:
                last_time = last_time.replace(tzinfo=None)
            if current_db_time.tzinfo:
                current_db_time = current_db_time.replace(tzinfo=None)
            
            # If state is same and less than 15 minutes since last record, skip storing
            time_diff = current_db_time - last_time
            if last_state == prediction['state'] and time_diff.total_seconds() < 900:
                should_store = False
                print(f"DEBUG: Throttling prediction for user {user_id}. State '{last_state}' unchanged for {time_diff.total_seconds():.0f}s")
            else:
                reason = "state change" if last_state != prediction['state'] else "heartbeat"
                print(f"DEBUG: Storing prediction for user {user_id}. Reason: {reason} (last state: {last_state}, current: {prediction['state']})")
        else:
            print(f"DEBUG: First prediction for user {user_id}. Storing.")
        
        if should_store:
            cursor.execute("""
                INSERT INTO predictions 
                (user_id, state, confidence, top_factors, model_version, features_used)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                user_id,
                prediction['state'],
                prediction['confidence'],
                json.dumps(prediction['top_factors']),
                predictor.model_version,
                json.dumps(features)
            ))
            conn.commit()
        
        cursor.close()
        conn.close()
        
        # Emit WebSocket update (would need to call backend API)
        return jsonify(prediction)
        
    except Exception as e:
        print(f"Error processing activity: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        user_id = data.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'Missing user_id'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Get recent activities
        cursor.execute("""
            SELECT * FROM user_activity_logs 
            WHERE user_id = %s 
            ORDER BY timestamp DESC 
            LIMIT 1000
        """, (user_id,))
        
        activities = cursor.fetchall()
        
        if len(activities) < 5:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Insufficient data'}), 400
        
        df = pd.DataFrame(activities)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        features = feature_engineer.engineer_features(df, user_id)
        prediction = predictor.predict(features)
        
        cursor.close()
        conn.close()
        
        return jsonify(prediction)
        
    except Exception as e:
        print(f"Error in predict: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/retrain', methods=['POST'])
def retrain():
    try:
        print("🔄 Starting model retraining...")
        
        # Retrain model
        predictor.train_model()
        
        # Get metrics
        metrics = predictor.get_metrics()
        
        # Store metrics in database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO model_metrics 
            (model_name, model_version, accuracy, precision, recall, f1_score, feature_importance, metadata)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            'FatiguePredictor',
            predictor.model_version,
            metrics['accuracy'],
            metrics['precision'],
            metrics['recall'],
            metrics['f1_score'],
            json.dumps(metrics['feature_importance']),
            json.dumps(metrics.get('metadata', {}))
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("✅ Model retraining completed")
        return jsonify({
            'message': 'Model retrained successfully',
            'metrics': metrics
        })
        
    except Exception as e:
        print(f"Error in retrain: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/feature-importance', methods=['GET'])
def feature_importance():
    try:
        importance = predictor.get_feature_importance()
        return jsonify(importance)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv('ML_SERVICE_PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=True)

