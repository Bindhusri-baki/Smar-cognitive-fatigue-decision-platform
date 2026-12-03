# 🎯 SCFDIP Project Summary

## Project Overview

**Smart Cognitive Fatigue & Decision Intelligence Platform (SCFDIP)** is a real-time ML-powered system that analyzes user app/web interaction behavior to predict Mental Fatigue, Boredom, and Decision Fatigue, with dynamic UI and chatbot interventions.

## 🏗️ Architecture

```
React Dashboard (Frontend)
   ↓ REST + WebSocket
Node.js API Gateway (Backend)
   ├── PostgreSQL (events, users, predictions)
   └── Python ML Service
        ├── Feature Engineering
        ├── Lag Models
        └── Ensemble Predictor
```

## 📊 Key Features

### 1. User Portal
- ✅ Real-time fatigue meter with confidence scores
- ✅ 24-hour session timeline (Recharts)
- ✅ Weekly insights and statistics
- ✅ AI chatbot with fatigue-aware responses
- ✅ WebSocket real-time updates

### 2. Admin Portal
- ✅ User analytics dashboard
- ✅ Model accuracy metrics
- ✅ Predictions distribution (Pie charts)
- ✅ Feature importance visualization

### 3. ML Ops Portal
- ✅ Model retraining interface
- ✅ Drift detection monitoring
- ✅ Threshold tuning controls

## 🧠 ML Implementation

### Models
- **XGBoost**: Primary classification model
- **Random Forest**: Feature importance + ensemble voting
- **Lag-based Ensemble**: Temporal prediction accuracy

### Features Engineered
- Window-based: 5min, 30min, 1hour
- Lag features: t-1, t-2, t-3 hours
- Session features: length, apps used, action duration
- Time features: hour, night usage, weekend

### Prediction States
1. **NORMAL**: Healthy cognitive state
2. **ALERT**: Unusual patterns detected
3. **MODERATE_FATIGUE**: Some fatigue signs
4. **DECISION_FATIGUE**: High cognitive load

### Accuracy Target
- Synthetic data: 85-92%
- Lag ensemble improves temporal accuracy
- Feature explainability included

## 🛠️ Tech Stack

### Frontend
- React.js 18 + TypeScript
- Vite (build tool)
- Tailwind CSS (styling)
- Recharts (analytics charts)
- Socket.io-client (real-time)
- Framer Motion (animations)
- Lucide React (icons)

### Backend
- Node.js + Express
- PostgreSQL (timeseries-friendly)
- Socket.io (WebSocket)
- JWT authentication
- REST + WebSocket APIs

### ML Service
- Python 3.9+
- Flask (API server)
- XGBoost (gradient boosting)
- scikit-learn (Random Forest)
- pandas (data processing)
- psycopg2 (PostgreSQL)

## 📁 Project Structure

```
scfdip/
├── frontend/              # React frontend
│   ├── src/
│   │   ├── pages/        # User, Admin, ML Ops portals
│   │   ├── components/   # Reusable components
│   │   ├── contexts/     # Auth context
│   │   └── services/     # API & Socket services
│   └── package.json
│
├── backend/               # Node.js backend
│   ├── routes/          # API routes (auth, users, activities, predictions, admin)
│   ├── db/              # Database schema & connection
│   ├── socket/          # WebSocket handlers
│   ├── middleware/      # Auth middleware
│   └── server.js        # Express server
│
├── ml-service/          # Python ML service
│   ├── app.py           # Flask API
│   ├── models.py        # XGBoost + Random Forest
│   ├── feature_engineering.py
│   ├── data_generator.py
│   └── requirements.txt
│
└── README.md
```

## 🚀 Quick Start

1. **Install dependencies**: `npm run install:all`
2. **Setup database**: Create PostgreSQL DB and run migrations
3. **Generate data**: `python ml-service/generate_synthetic_data.py`
4. **Start services**:
   - Backend: `cd backend && npm run dev`
   - ML Service: `cd ml-service && python app.py`
   - Frontend: `cd frontend && npm run dev`

## 🎨 UI Design

### Color Palette
- Primary: Indigo (#4F46E5)
- Accent: Teal (#14B8A6)
- Warning: Amber (#F59E0B)
- Danger: Rose (#EF4444)
- Background: Slate (#0F172A)

### Design Features
- Glassmorphism cards
- Dark mode default
- Smooth animations (Framer Motion)
- Minimal, clean charts

## 📈 Dataset

### Synthetic Data Generator
- Realistic behavioral patterns
- Fatigue indicators (high switching, long sessions, night usage)
- Multiple users over 30 days
- Realistic app usage patterns

### Database Tables
1. `users` - User accounts
2. `user_activity_logs` - Timeseries activity data
3. `derived_features` - Engineered features (windows)
4. `predictions` - ML predictions
5. `model_metrics` - Model performance metrics

## 🤖 AI Chatbot

- Reads fatigue predictions
- Contextual suggestions
- Dynamic tone based on state
- Break recommendations
- Activity pattern analysis

## ✅ Viva-Ready Features

1. **Three Complete Portals** (User, Admin, ML Ops)
2. **Real-time Updates** (WebSocket)
3. **ML Model Explainability** (Feature importance)
4. **Synthetic Data Generation** (Realistic patterns)
5. **Ensemble ML Models** (XGBoost + Random Forest)
6. **Lag-based Features** (Temporal accuracy)
7. **Beautiful UI** (Glassmorphism, animations)
8. **Complete Documentation** (Setup guides, README)

## 🎓 Academic Highlights

- **Lag-based Ensemble**: Temporal prediction improvement
- **Feature Engineering**: Sliding windows + lag features
- **Rule-based Labeling**: Semi-supervised learning approach
- **Real-time Processing**: Activity → Features → Prediction pipeline
- **Model Retraining**: ML Ops capabilities
- **Drift Detection**: Model monitoring

## 📝 Next Steps (Optional Enhancements)

1. Browser extension for real activity tracking
2. More ML models (LSTM for sequences)
3. User feedback loop for model improvement
4. Advanced drift detection algorithms
5. Multi-user collaborative features
6. Export reports (PDF, CSV)

---

**Built with ❤️ for CSE-A Project**

