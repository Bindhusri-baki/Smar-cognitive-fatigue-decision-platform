// Migration script to add app_type column
// Run with: node backend/db/migrations/run_migration.js

import pkg from 'pg';
const { Pool } = pkg;
import dotenv from 'dotenv';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

dotenv.config({ path: join(__dirname, '../../../.env') });

const pool = new Pool({
    host: process.env.DB_HOST || 'localhost',
    port: parseInt(process.env.DB_PORT || '5432'),
    database: process.env.DB_NAME || 'scfdip',
    user: process.env.DB_USER || 'postgres',
    password: process.env.DB_PASSWORD || 'postgres',
});

async function runMigration() {
    const client = await pool.connect();
    try {
        console.log('🔄 Running migration: add_app_type');

        // Add app_type column
        await client.query(`
      ALTER TABLE user_activity_logs 
      ADD COLUMN IF NOT EXISTS app_type VARCHAR(20);
    `);
        console.log('✅ Added app_type column');

        // Add index for better query performance
        await client.query(`
      CREATE INDEX IF NOT EXISTS idx_activity_app_type 
        ON user_activity_logs(app_type);
    `);
        console.log('✅ Added index on app_type');

        console.log('✅ Migration completed successfully');
    } catch (error) {
        console.error('❌ Migration failed:', error);
        throw error;
    } finally {
        client.release();
        await pool.end();
    }
}

runMigration().catch(console.error);
