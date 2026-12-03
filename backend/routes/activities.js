import express from 'express';
import { query } from '../db/connection.js';
import { authenticate } from '../middleware/auth.js';
import axios from 'axios';

const router = express.Router();

// Log user activity
router.post('/', authenticate, async (req, res) => {
  try {
    const { app_name, app_type, action, duration_sec, scroll_speed, click_delay_ms, session_id, metadata } = req.body;
    const user_id = req.user.userId;

    const result = await query(
      `INSERT INTO user_activity_logs 
       (user_id, app_name, app_type, action, duration_sec, scroll_speed, click_delay_ms, session_id, metadata)
       VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
       RETURNING *`,
      [user_id, app_name, app_type, action, duration_sec, scroll_speed, click_delay_ms, session_id, JSON.stringify(metadata || {})]
    );

    // Trigger feature engineering and prediction
    try {
      await axios.post(`${process.env.ML_SERVICE_URL || 'http://localhost:5001'}/api/process-activity`, {
        user_id,
        activity: result.rows[0]
      });
    } catch (mlError) {
      console.error('ML service error:', mlError.message);
    }

    res.status(201).json(result.rows[0]);
  } catch (error) {
    console.error('Activity log error:', error);
    res.status(500).json({ error: 'Failed to log activity' });
  }
});

// Get user activities
router.get('/', authenticate, async (req, res) => {
  try {
    const user_id = req.user.userId;
    const { limit = 100, offset = 0, start_date, end_date } = req.query;

    let queryText = 'SELECT * FROM user_activity_logs WHERE user_id = $1';
    const params = [user_id];
    let paramIndex = 2;

    if (start_date) {
      queryText += ` AND timestamp >= $${paramIndex}`;
      params.push(start_date);
      paramIndex++;
    }

    if (end_date) {
      queryText += ` AND timestamp <= $${paramIndex}`;
      params.push(end_date);
      paramIndex++;
    }

    queryText += ` ORDER BY timestamp DESC LIMIT $${paramIndex} OFFSET $${paramIndex + 1}`;
    params.push(parseInt(limit), parseInt(offset));

    const result = await query(queryText, params);
    res.json(result.rows);
  } catch (error) {
    console.error('Get activities error:', error);
    res.status(500).json({ error: 'Failed to fetch activities' });
  }
});

// Get session summary
router.get('/session/:sessionId', authenticate, async (req, res) => {
  try {
    const { sessionId } = req.params;
    const user_id = req.user.userId;

    const result = await query(
      `SELECT 
        COUNT(*) as total_actions,
        SUM(duration_sec) as total_duration,
        AVG(scroll_speed) as avg_scroll_speed,
        AVG(click_delay_ms) as avg_click_delay,
        COUNT(DISTINCT app_name) as apps_used,
        MIN(timestamp) as session_start,
        MAX(timestamp) as session_end
       FROM user_activity_logs
       WHERE user_id = $1 AND session_id = $2`,
      [user_id, sessionId]
    );

    res.json(result.rows[0]);
  } catch (error) {
    console.error('Session summary error:', error);
    res.status(500).json({ error: 'Failed to fetch session summary' });
  }
});

export default router;

