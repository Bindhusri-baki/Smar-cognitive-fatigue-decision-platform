import express from 'express';
import { query } from '../db/connection.js';
import { authenticate } from '../middleware/auth.js';

const router = express.Router();

// Get current user profile
router.get('/me', authenticate, async (req, res) => {
  try {
    const user_id = req.user.userId;

    const result = await query(
      'SELECT id, username, email, role, created_at FROM users WHERE id = $1',
      [user_id]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'User not found' });
    }

    res.json(result.rows[0]);
  } catch (error) {
    console.error('Get user error:', error);
    res.status(500).json({ error: 'Failed to fetch user' });
  }
});

// Get user stats
router.get('/stats', authenticate, async (req, res) => {
  try {
    const user_id = req.user.userId;
    const { days = 7 } = req.query;

    // Activity stats (Historical)
    const historicalStats = await query(
      `WITH session_totals AS (
        SELECT session_id, SUM(duration_sec) as total_duration
        FROM user_activity_logs
        WHERE user_id = $1
        AND timestamp >= NOW() - INTERVAL '${parseInt(days)} days'
        GROUP BY session_id
      )
      SELECT 
        (SELECT COUNT(*) FROM user_activity_logs WHERE user_id = $1 AND timestamp >= NOW() - INTERVAL '${parseInt(days)} days') as total_activities,
        (SELECT COUNT(DISTINCT DATE(timestamp)) FROM user_activity_logs WHERE user_id = $1 AND timestamp >= NOW() - INTERVAL '${parseInt(days)} days') as active_days,
        (SELECT COALESCE(AVG(total_duration), 0) FROM session_totals) as avg_session_duration,
        (SELECT COUNT(DISTINCT app_name) FROM user_activity_logs WHERE user_id = $1 AND timestamp >= NOW() - INTERVAL '${parseInt(days)} days') as unique_apps,
        (SELECT COALESCE(JSONB_AGG(app_row), '[]') FROM (
          SELECT app_name as name, app_type, COUNT(*) as count 
          FROM user_activity_logs 
          WHERE user_id = $1 AND timestamp >= NOW() - INTERVAL '${parseInt(days)} days'
          GROUP BY app_name, app_type
          ORDER BY count DESC
        ) app_row) as app_list,
        (SELECT COALESCE(JSONB_AGG(act_stats), '[]') FROM (
          SELECT action, COUNT(*) as count, SUM(duration_sec) as total_duration 
          FROM user_activity_logs 
          WHERE user_id = $1 AND timestamp >= NOW() - INTERVAL '${parseInt(days)} days'
          GROUP BY action
        ) act_stats) as action_stats`,
      [user_id]
    );

    // Today's Activity Stats
    const todayStats = await query(
      `SELECT 
        COALESCE(SUM(count), 0)::INTEGER as total_activities,
        COUNT(*)::INTEGER as unique_apps,
        COALESCE(SUM(total_duration), 0)::INTEGER as total_duration,
        COALESCE(JSONB_AGG(app_row), '[]') as app_list
       FROM (
         SELECT app_name as name, app_type, COUNT(*) as count, SUM(duration_sec) as total_duration
         FROM user_activity_logs 
         WHERE user_id = $1 AND timestamp >= CURRENT_DATE
         GROUP BY app_name, app_type
         ORDER BY count DESC
       ) app_row`,
      [user_id]
    );

    // Fatigue stats
    const fatigueStats = await query(
      `SELECT 
        state,
        COUNT(*) as count,
        AVG(confidence) as avg_confidence
       FROM predictions
       WHERE user_id = $1 
       AND timestamp >= NOW() - INTERVAL '${parseInt(days)} days'
       GROUP BY state`,
      [user_id]
    );

    res.json({
      activity: historicalStats.rows[0],
      today: todayStats.rows[0] || { total_activities: 0, unique_apps: 0, app_list: [] },
      fatigue: fatigueStats.rows
    });
  } catch (error) {
    console.error('Get user stats error:', error);
    res.status(500).json({ error: 'Failed to fetch stats' });
  }
});

export default router;

