import pkg from 'pg';
const { Pool } = pkg;
import dotenv from 'dotenv';

dotenv.config();

const pool = new Pool({
  host: process.env.DB_HOST || 'localhost',
  port: process.env.DB_PORT || 5432,
  database: process.env.DB_NAME || 'scfdip',
  user: process.env.DB_USER || 'postgres',
  password: process.env.DB_PASSWORD || 'postgres',
  max: 20,
  idleTimeoutMillis: 30000,
  connectionTimeoutMillis: 2000,
});

export const query = async (text, params) => {
  const start = Date.now();
  try {
    const res = await pool.query(text, params);
    const duration = Date.now() - start;
    console.log('Executed query', { text, duration, rows: res.rowCount });
    return res;
  } catch (error) {
    console.error('Query error', { text, error: error.message });
    throw error;
  }
};

export const initDB = async () => {
  try {
    // Test connection
    await pool.query('SELECT NOW()');
    console.log('✅ Database connected');
    
    // Run migrations
    await runMigrations();
    return true;
  } catch (error) {
    console.error('❌ Database connection failed:', error);
    throw error;
  }
};

const runMigrations = async () => {
  const migrations = [
    // Users table
    `CREATE TABLE IF NOT EXISTS users (
      id SERIAL PRIMARY KEY,
      username VARCHAR(50) UNIQUE NOT NULL,
      email VARCHAR(100) UNIQUE NOT NULL,
      password_hash VARCHAR(255) NOT NULL,
      role VARCHAR(20) DEFAULT 'user',
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )`,
    
    // User activity logs
    `CREATE TABLE IF NOT EXISTS user_activity_logs (
      id SERIAL PRIMARY KEY,
      user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
      timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      app_name VARCHAR(100),
      action VARCHAR(50),
      duration_sec INTEGER,
      scroll_speed DECIMAL(10,2),
      click_delay_ms INTEGER,
      session_id VARCHAR(100),
      metadata JSONB
    )`,
    
    // Create index for timeseries queries
    `CREATE INDEX IF NOT EXISTS idx_activity_user_timestamp 
     ON user_activity_logs(user_id, timestamp DESC)`,
    
    // Derived features (5-min / 1-hour windows)
    `CREATE TABLE IF NOT EXISTS derived_features (
      id SERIAL PRIMARY KEY,
      user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
      window_start TIMESTAMP NOT NULL,
      window_end TIMESTAMP NOT NULL,
      window_type VARCHAR(20) NOT NULL, -- '5min', '30min', '1hour'
      switch_rate DECIMAL(10,2),
      avg_scroll_speed DECIMAL(10,2),
      session_length INTEGER,
      idle_ratio DECIMAL(5,2),
      night_usage BOOLEAN,
      click_delay_avg INTEGER,
      features JSONB,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )`,
    
    // Create index for feature queries
    `CREATE INDEX IF NOT EXISTS idx_features_user_window 
     ON derived_features(user_id, window_start DESC)`,
    
    // Predictions
    `CREATE TABLE IF NOT EXISTS predictions (
      id SERIAL PRIMARY KEY,
      user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
      timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      state VARCHAR(50) NOT NULL, -- 'ALERT', 'MODERATE_FATIGUE', 'DECISION_FATIGUE', 'NORMAL'
      confidence DECIMAL(5,2),
      top_factors JSONB,
      model_version VARCHAR(50),
      features_used JSONB,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )`,
    
    // Create index for prediction queries
    `CREATE INDEX IF NOT EXISTS idx_predictions_user_timestamp 
     ON predictions(user_id, timestamp DESC)`,
    
    // Model metrics
    `CREATE TABLE IF NOT EXISTS model_metrics (
      id SERIAL PRIMARY KEY,
      model_name VARCHAR(100) NOT NULL,
      model_version VARCHAR(50),
      accuracy DECIMAL(5,2),
      precision DECIMAL(5,2),
      recall DECIMAL(5,2),
      f1_score DECIMAL(5,2),
      feature_importance JSONB,
      training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      metadata JSONB
    )`
  ];
  
  for (const migration of migrations) {
    try {
      await pool.query(migration);
    } catch (error) {
      console.error('Migration error:', error.message);
    }
  }
  
  console.log('✅ Database migrations completed');
};
