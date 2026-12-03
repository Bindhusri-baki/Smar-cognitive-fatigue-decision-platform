# 🔥 Smart Cognitive Fatigue & Decision Intelligence Platform (SCFDIP)

A real-time platform that analyzes user app/web interaction behavior to predict Mental Fatigue, Boredom, and Decision Fatigue, with dynamic UI and chatbot interventions.

## 🏗️ Architecture

```
React Dashboard (Frontend)
   |
   | REST + WebSocket
   |
Node.js API Gateway (Backend)
   |
   |---- PostgreSQL (events, users, predictions)
   |
   |---- Python ML Service
            |
            |-- Feature Engineering
            |-- Lag Models
            |-- Ensemble Predictor
```

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.9+
- PostgreSQL 14+

### Installation

```bash
# Install all dependencies
npm run install:all

# Setup database
cd backend
npm run db:migrate

# Generate synthetic data
cd ml-service
python generate_synthetic_data.py
```

### Run Development Servers

```bash
# Terminal 1: Frontend
npm run dev:frontend

# Terminal 2: Backend
npm run dev:backend

# Terminal 3: ML Service
npm run dev:ml
```

## 📊 Portals

1. **User Portal** - Real-time fatigue meter, session timeline, chatbot
2. **Admin Portal** - User analytics, model accuracy, feature importance
3. **ML Ops Portal** - Model retraining, drift detection, threshold tuning

## 🧠 ML Models

- **XGBoost** - Main classification model
- **Random Forest** - Feature importance analysis
- **Lag-based Ensemble** - Temporal prediction accuracy

## 🎨 Tech Stack

**Frontend:** React.js, TypeScript, Vite, Tailwind CSS, Recharts, Socket.io, Framer Motion

**Backend:** Node.js, Express, PostgreSQL, WebSocket

**ML:** Python, XGBoost, scikit-learn, pandas, numpy

## 📈 Accuracy Target

- Synthetic data: 85-92%
- Lag ensemble: Better temporal accuracy
- Feature explainability included

