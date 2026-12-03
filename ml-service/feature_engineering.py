import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import psycopg2
from psycopg2.extras import RealDictCursor
import os
import json
from dotenv import load_dotenv

load_dotenv()

class FeatureEngineer:
    def __init__(self):
        self.window_sizes = ['5min', '30min', '1hour']
    
    def get_db_connection(self):
        return psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=os.getenv('DB_PORT', '5432'),
            database=os.getenv('DB_NAME', 'scfdip'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'postgres')
        )
    
    def engineer_features(self, df, user_id):
        """
        Engineer features from activity logs
        Returns a dictionary of features
        """
        if df.empty:
            return {}
        
        df = df.sort_values('timestamp')
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        now = datetime.now()
        
        # Window-based features
        features = {}
        
        # 5-minute window
        window_5min = df[df['timestamp'] >= now - timedelta(minutes=5)]
        features.update(self._compute_window_features(window_5min, '5min'))
        
        # 30-minute window
        window_30min = df[df['timestamp'] >= now - timedelta(minutes=30)]
        features.update(self._compute_window_features(window_30min, '30min'))
        
        # 1-hour window
        window_1hour = df[df['timestamp'] >= now - timedelta(hours=1)]
        features.update(self._compute_window_features(window_1hour, '1hour'))
        
        # Lag features (t-1, t-2, t-3 hours)
        features.update(self._compute_lag_features(df, now))
        
        # Session features
        features.update(self._compute_session_features(df))
        
        # Time-based features
        features.update(self._compute_time_features(now))
        
        # Store derived features in database
        self._store_derived_features(user_id, features, now)
        
        return features
    
    def _compute_window_features(self, window_df, window_name):
        """Compute features for a time window"""
        if window_df.empty:
            return {
                f'{window_name}_switch_rate': 0,
                f'{window_name}_avg_scroll_speed': 0,
                f'{window_name}_session_length': 0,
                f'{window_name}_idle_ratio': 0,
                f'{window_name}_click_delay_avg': 0,
            }
        
        # App switching rate (switches per minute)
        unique_apps = window_df['app_name'].nunique()
        duration_minutes = (window_df['timestamp'].max() - window_df['timestamp'].min()).total_seconds() / 60
        switch_rate = unique_apps / max(duration_minutes, 1)
        
        # Average scroll speed
        scroll_speeds = window_df['scroll_speed'].dropna()
        avg_scroll_speed = scroll_speeds.mean() if not scroll_speeds.empty else 0
        
        # Session length (total duration)
        session_length = window_df['duration_sec'].sum()
        
        # Idle ratio (time between actions)
        if len(window_df) > 1:
            time_diffs = window_df['timestamp'].diff().dt.total_seconds()
            idle_time = time_diffs[time_diffs > 5].sum()  # >5 seconds considered idle
            total_time = (window_df['timestamp'].max() - window_df['timestamp'].min()).total_seconds()
            idle_ratio = idle_time / max(total_time, 1)
        else:
            idle_ratio = 0
        
        # Average click delay
        click_delays = window_df['click_delay_ms'].dropna()
        click_delay_avg = click_delays.mean() if not click_delays.empty else 0
        
        return {
            f'{window_name}_switch_rate': float(switch_rate),
            f'{window_name}_avg_scroll_speed': float(avg_scroll_speed),
            f'{window_name}_session_length': int(session_length),
            f'{window_name}_idle_ratio': float(idle_ratio),
            f'{window_name}_click_delay_avg': float(click_delay_avg),
        }
    
    def _compute_lag_features(self, df, now):
        """Compute lag features (t-1, t-2, t-3 hours)"""
        features = {}
        
        for lag_hours in [1, 2, 3]:
            lag_start = now - timedelta(hours=lag_hours+1)
            lag_end = now - timedelta(hours=lag_hours)
            
            lag_window = df[(df['timestamp'] >= lag_start) & (df['timestamp'] < lag_end)]
            
            if not lag_window.empty:
                features[f'lag_{lag_hours}h_switch_rate'] = float(lag_window['app_name'].nunique() / max((lag_end - lag_start).total_seconds() / 60, 1))
                features[f'lag_{lag_hours}h_avg_scroll'] = float(lag_window['scroll_speed'].mean() if not lag_window['scroll_speed'].isna().all() else 0)
            else:
                features[f'lag_{lag_hours}h_switch_rate'] = 0.0
                features[f'lag_{lag_hours}h_avg_scroll'] = 0.0
        
        return features
    
    def _compute_session_features(self, df):
        """Compute session-level features"""
        if df.empty:
            return {
                'current_session_length': 0,
                'total_apps_used': 0,
                'avg_action_duration': 0,
            }
        
        # Current session (assuming last session_id)
        last_session = df.iloc[-1]['session_id'] if 'session_id' in df.columns else None
        session_df = df[df['session_id'] == last_session] if last_session else df.tail(100)
        
        return {
            'current_session_length': int(session_df['duration_sec'].sum()),
            'total_apps_used': int(df['app_name'].nunique()),
            'avg_action_duration': float(df['duration_sec'].mean() if not df['duration_sec'].isna().all() else 0),
        }
    
    def _compute_time_features(self, now):
        """Compute time-based features"""
        hour = now.hour
        
        return {
            'hour_of_day': hour,
            'night_usage': 1 if hour >= 22 or hour < 6 else 0,
            'is_weekend': 1 if now.weekday() >= 5 else 0,
        }
    
    def _store_derived_features(self, user_id, features, timestamp):
        """Store derived features in database"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()
            
            # Store for 1-hour window (most comprehensive)
            window_end = timestamp
            window_start = timestamp - timedelta(hours=1)
            
            cursor.execute("""
                INSERT INTO derived_features 
                (user_id, window_start, window_end, window_type, switch_rate, 
                 avg_scroll_speed, session_length, idle_ratio, night_usage, 
                 click_delay_avg, features)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                user_id,
                window_start,
                window_end,
                '1hour',
                features.get('1hour_switch_rate', 0),
                features.get('1hour_avg_scroll_speed', 0),
                features.get('1hour_session_length', 0),
                features.get('1hour_idle_ratio', 0),
                bool(features.get('night_usage', 0)),
                features.get('1hour_click_delay_avg', 0),
                json.dumps(features)
            ))
            
            conn.commit()
            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Error storing derived features: {str(e)}")

