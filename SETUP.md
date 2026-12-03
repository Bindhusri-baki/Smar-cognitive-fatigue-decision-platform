# 🚀 SCFDIP Setup Guide

## Prerequisites

- **Node.js** 18+ (for frontend and backend)
- **Python** 3.9+ (for ML service)
- **PostgreSQL** 14+ (database)

## Installation Steps

### 1. Install Dependencies

```bash
# Install all dependencies
npm run install:all
```

Or manually:

```bash
# Root
npm install

# Frontend
cd frontend
npm install

# Backend
cd ../backend
npm install

# ML Service
cd ../ml-service
pip install -r requirements.txt
```

### 2. Database Setup

1. Create PostgreSQL database:
```sql
CREATE DATABASE scfdip;
```

2. Update environment variables:
```bash
# Backend (.env)
DB_HOST=localhost
DB_PORT=5432
DB_NAME=scfdip
DB_USER=postgres
DB_PASSWORD=your_password
JWT_SECRET=your-secret-key
ML_SERVICE_URL=http://localhost:5001
CORS_ORIGIN=http://localhost:5173

# ML Service (.env)
DB_HOST=localhost
DB_PORT=5432
DB_NAME=scfdip
DB_USER=postgres
DB_PASSWORD=your_password
ML_SERVICE_PORT=5001
```

3. Run migrations:
```bash
cd backend
npm run db:migrate
```

### 3. Generate Synthetic Data

**Important:** Make sure database migrations are run first (Step 2)!

```bash
cd ml-service
python generate_synthetic_data.py
```

**Optional:** Generate more data with custom parameters:
```bash
python generate_synthetic_data.py 20 60  # 20 users, 60 days
```

This will create:
- Test users (if they don't exist)
- Realistic activity logs
- Behavioral patterns with fatigue indicators
- Fatigue patterns (high switching, long sessions, night usage)

### 4. Train Initial ML Model

The ML service will automatically train a model on first run, but you can also:

```bash
cd ml-service
python -c "from models import FatiguePredictor; p = FatiguePredictor(); p.train_model()"
```

### 5. Start Services

**Terminal 1 - Backend:**
```bash
cd backend
npm run dev
# Runs on http://localhost:5000
```

**Terminal 2 - ML Service:**
```bash
cd ml-service
python app.py
# Runs on http://localhost:5001
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm run dev
# Runs on http://localhost:5173
```

### 6. Access the Application

- **User Portal**: http://localhost:5173/user
- **Admin Portal**: http://localhost:5173/admin
- **ML Ops Portal**: http://localhost:5173/ml-ops

## Default Credentials

After generating synthetic data, you can create a user via the registration endpoint or directly in the database.

To create an admin user:
```sql
INSERT INTO users (username, email, password_hash, role)
VALUES ('admin', 'admin@example.com', '$2a$10$...', 'admin');
```

(Use bcrypt to hash password: `bcrypt.hash('password', 10)`)

## Project Structure

```
scfdip/
├── frontend/          # React + TypeScript + Vite
│   ├── src/
│   │   ├── pages/    # User, Admin, ML Ops portals
│   │   ├── components/
│   │   └── services/
├── backend/           # Node.js + Express
│   ├── routes/       # API routes
│   ├── db/           # Database schema
│   └── socket/       # WebSocket handlers
├── ml-service/       # Python ML service
│   ├── models.py     # XGBoost + Random Forest
│   ├── feature_engineering.py
│   └── data_generator.py
└── README.md
```

## Features

✅ **User Portal**
- Real-time fatigue meter
- Session timeline (24-hour view)
- Daily insights
- AI chatbot with fatigue-aware responses

✅ **Admin Portal**
- User analytics
- Model accuracy metrics
- Predictions distribution
- Feature importance

✅ **ML Ops Portal**
- Model retraining
- Drift detection
- Threshold tuning

## Troubleshooting

### Database Connection Issues
- Verify PostgreSQL is running
- Check credentials in `.env` files
- Ensure database exists

### ML Service Not Starting
- Check Python version (3.9+)
- Install dependencies: `pip install -r requirements.txt`
- Verify database connection

### Frontend Build Errors
- Clear node_modules and reinstall
- Check TypeScript version compatibility
- Verify all environment variables

## Next Steps

1. Generate more synthetic data for better model training
2. Customize fatigue thresholds in ML Ops portal
3. Integrate with browser extension for real activity tracking
4. Add more ML models or ensemble methods

