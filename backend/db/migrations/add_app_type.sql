-- Migration: Add app_type column to user_activity_logs
-- Date: 2026-02-16
-- Description: Adds app_type column to distinguish between mobile and web applications

-- Add app_type column
ALTER TABLE user_activity_logs 
ADD COLUMN IF NOT EXISTS app_type VARCHAR(20);

-- Add index for better query performance
CREATE INDEX IF NOT EXISTS idx_activity_app_type 
  ON user_activity_logs(app_type);

-- Optional: Add comment to document the column
COMMENT ON COLUMN user_activity_logs.app_type IS 'Type of application: mobile or web';
