import psycopg2
from psycopg2.extras import RealDictCursor
import random
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import json

load_dotenv()

# Apps and actions for realistic data
APPS = ['YouTube', 'Instagram', 'Facebook', 'Twitter', 'WhatsApp', 'Chrome', 'Gmail', 'Spotify', 'Netflix', 'TikTok']
ACTIONS = ['scroll', 'click', 'type', 'swipe', 'tap', 'view', 'pause', 'play']

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5432'),
        database=os.getenv('DB_NAME', 'scfdip'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'postgres')
    )

def generate_synthetic_data(num_users=10, days=30):
    """
    Generate synthetic user activity data
    Creates realistic behavioral patterns with fatigue indicators
    """
    print(f"🔄 Generating synthetic data for {num_users} users over {days} days...")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get existing user IDs or create test users
    cursor.execute("SELECT id FROM users LIMIT %s", (num_users,))
    existing_users = cursor.fetchall()
    
    if len(existing_users) < num_users:
        # Create test users if needed
        for i in range(num_users - len(existing_users)):
            cursor.execute("""
                INSERT INTO users (username, email, password_hash, role)
                VALUES (%s, %s, %s, %s)
                RETURNING id
            """, (
                f'testuser{i+1}',
                f'testuser{i+1}@example.com',
                'hashed_password',  # In real app, use bcrypt
                'user'
            ))
            user_id = cursor.fetchone()[0]
            existing_users.append((user_id,))
    
    user_ids = [row[0] for row in existing_users]
    
    # Generate activities
    start_date = datetime.now() - timedelta(days=days)
    total_activities = 0
    
    for user_id in user_ids:
        current_date = start_date
        session_id = f"session_{user_id}_{int(current_date.timestamp())}"
        
        while current_date < datetime.now():
            # Simulate different usage patterns
            hour = current_date.hour
            
            # More activity during day, less at night (but some night usage for fatigue)
            if 6 <= hour < 22:
                activities_per_hour = random.randint(10, 30)
            else:
                activities_per_hour = random.randint(2, 10)
            
            # Generate activities for this hour
            for _ in range(activities_per_hour):
                # Simulate fatigue patterns
                is_fatigued = random.random() < 0.2  # 20% chance of fatigue
                is_night = hour >= 22 or hour < 6
                is_long_session = random.random() < 0.15  # 15% long sessions
                
                # Adjust parameters based on fatigue
                if is_fatigued or is_night or is_long_session:
                    scroll_speed = random.uniform(0.3, 1.2)  # Slower scrolling
                    click_delay = random.randint(600, 2000)  # Higher delay
                    duration = random.randint(30, 120)  # Longer duration (hesitation)
                else:
                    scroll_speed = random.uniform(1.5, 3.0)  # Normal scrolling
                    click_delay = random.randint(100, 500)  # Normal delay
                    duration = random.randint(5, 60)  # Normal duration
                
                # App switching (higher when fatigued)
                if is_fatigued:
                    app_name = random.choice(APPS)  # More random switching
                else:
                    # Tend to stick to same app
                    app_name = random.choice(APPS[:5])  # Top 5 apps
                
                action = random.choice(ACTIONS)
                
                # Insert activity
                cursor.execute("""
                    INSERT INTO user_activity_logs 
                    (user_id, timestamp, app_name, action, duration_sec, 
                     scroll_speed, click_delay_ms, session_id, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    user_id,
                    current_date,
                    app_name,
                    action,
                    duration,
                    round(scroll_speed, 2),
                    click_delay,
                    session_id,
                    json.dumps({
                        'is_fatigued': is_fatigued,
                        'is_night': is_night,
                        'is_long_session': is_long_session
                    })
                ))
                
                total_activities += 1
                
                # Advance time (random interval between activities)
                interval = random.randint(30, 300)  # 30 seconds to 5 minutes
                current_date += timedelta(seconds=interval)
            
            # Move to next hour
            current_date = current_date.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
            
            # New session sometimes
            if random.random() < 0.3:
                session_id = f"session_{user_id}_{int(current_date.timestamp())}"
    
    conn.commit()
    cursor.close()
    conn.close()
    
    print(f"✅ Generated {total_activities} activities")
    return total_activities

if __name__ == '__main__':
    generate_synthetic_data(num_users=10, days=30)

