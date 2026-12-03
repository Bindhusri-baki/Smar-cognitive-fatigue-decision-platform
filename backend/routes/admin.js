import express from 'express';
import { query } from '../db/connection.js';
import { authenticate, requireAdmin } from '../middleware/auth.js';

const router = express.Router();

// All admin routes require authentication and admin role
router.use(authenticate);
router.use(requireAdmin);

// Get all users
router.get('/users', async (req, res) => {
  try {
    const result = await query(
      'SELECT id, username, email, role, created_at FROM users ORDER BY created_at DESC'
    );
    res.json(result.rows);
  } catch (error) {
    console.error('Get users error:', error);
    res.status(500).json({ error: 'Failed to fetch users' });
  }
});

// Get system analytics
router.get('/analytics', async (req, res) => {
  try {
    const { days = 7 } = req.query;
    
    // Total users
    const totalUsers = await query('SELECT COUNT(*) as count FROM users');
    
    // Total activities
    const totalActivities = await query(
      `SELECT COUNT(*) as count FROM user_activity_logs 
       WHERE timestamp >= NOW() - INTERVAL '${parseInt(days)} days'`
    );
    
    // Predictions distribution
    const predictionsDist = await query(
      `SELECT state, COUNT(*) as count 
       FROM predictions 
       WHERE timestamp >= NOW() - INTERVAL '${parseInt(days)} days'
       GROUP BY state`
    );
    
    // Model metrics
    const modelMetrics = await query(
      'SELECT * FROM model_metrics ORDER BY training_date DESC LIMIT 1'
    );
    
    res.json({
      total_users: parseInt(totalUsers.rows[0].count),
      total_activities: parseInt(totalActivities.rows[0].count),
      predictions_distribution: predictionsDist.rows,
      latest_model: modelMetrics.rows[0] || null
    });
  } catch (error) {
    console.error('Get analytics error:', error);
    res.status(500).json({ error: 'Failed to fetch analytics' });
  }
});

// Get model accuracy
router.get('/model/accuracy', async (req, res) => {
  try {
    const result = await query(
      'SELECT * FROM model_metrics ORDER BY training_date DESC LIMIT 10'
    );
    res.json(result.rows);
  } catch (error) {
    console.error('Get model accuracy error:', error);
    res.status(500).json({ error: 'Failed to fetch model accuracy' });
  }
});

// Trigger model retraining
router.post('/model/retrain', async (req, res) => {
  try {
    const axios = (await import('axios')).default;
    const response = await axios.post(
      `${process.env.ML_SERVICE_URL || 'http://localhost:5001'}/api/retrain`
    );
    res.json({ message: 'Retraining initiated', response: response.data });
  } catch (error) {
    console.error('Retrain error:', error);
    res.status(500).json({ error: 'Failed to trigger retraining' });
  }
});

export default router;

