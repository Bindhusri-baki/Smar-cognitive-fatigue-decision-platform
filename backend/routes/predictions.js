import express from 'express';
import { query } from '../db/connection.js';
import { authenticate } from '../middleware/auth.js';

const router = express.Router();

// Get latest prediction for user
router.get('/latest', authenticate, async (req, res) => {
  try {
    const user_id = req.user.userId;
    
    const result = await query(
      `SELECT * FROM predictions 
       WHERE user_id = $1 
       ORDER BY timestamp DESC 
       LIMIT 1`,
      [user_id]
    );
    
    if (result.rows.length === 0) {
      return res.json({ state: 'NORMAL', confidence: 0.5, top_factors: [] });
    }
    
    res.json(result.rows[0]);
  } catch (error) {
    console.error('Get prediction error:', error);
    res.status(500).json({ error: 'Failed to fetch prediction' });
  }
});

// Get prediction history
router.get('/history', authenticate, async (req, res) => {
  try {
    const user_id = req.user.userId;
    const { limit = 50, hours = 24 } = req.query;
    
    const result = await query(
      `SELECT * FROM predictions 
       WHERE user_id = $1 
       AND timestamp >= NOW() - INTERVAL '${parseInt(hours)} hours'
       ORDER BY timestamp DESC 
       LIMIT $2`,
      [user_id, parseInt(limit)]
    );
    
    res.json(result.rows);
  } catch (error) {
    console.error('Get prediction history error:', error);
    res.status(500).json({ error: 'Failed to fetch prediction history' });
  }
});

// Get prediction timeline (for charts)
router.get('/timeline', authenticate, async (req, res) => {
  try {
    const user_id = req.user.userId;
    const { hours = 24 } = req.query;
    
    const result = await query(
      `SELECT 
        DATE_TRUNC('hour', timestamp) as hour,
        state,
        AVG(confidence) as avg_confidence,
        COUNT(*) as prediction_count
       FROM predictions 
       WHERE user_id = $1 
       AND timestamp >= NOW() - INTERVAL '${parseInt(hours)} hours'
       GROUP BY DATE_TRUNC('hour', timestamp), state
       ORDER BY hour DESC`,
      [user_id]
    );
    
    res.json(result.rows);
  } catch (error) {
    console.error('Get timeline error:', error);
    res.status(500).json({ error: 'Failed to fetch timeline' });
  }
});

export default router;

