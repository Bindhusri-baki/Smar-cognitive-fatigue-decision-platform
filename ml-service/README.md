# ML Service - SCFDIP

Python-based ML service for fatigue prediction using XGBoost and Random Forest ensemble.

## Features

- **Feature Engineering**: Sliding windows (5min, 30min, 1hour), lag features
- **Models**: XGBoost (primary) + Random Forest (feature importance)
- **Ensemble**: Voting-based prediction
- **Synthetic Data Generation**: Realistic behavioral patterns

## Setup

```bash
pip install -r requirements.txt
```

## Usage

### Start Service
```bash
python app.py
```

### Generate Synthetic Data
```bash
python generate_synthetic_data.py
```

### Train Model
```python
from models import FatiguePredictor
predictor = FatiguePredictor()
predictor.train_model()
```

## API Endpoints

- `POST /api/process-activity` - Process new activity and predict
- `POST /api/predict` - Get prediction for user
- `POST /api/retrain` - Retrain models
- `GET /api/feature-importance` - Get feature importance

## Model Architecture

1. **Feature Engineering**
   - Window-based features (5min, 30min, 1hour)
   - Lag features (t-1, t-2, t-3 hours)
   - Session features
   - Time-based features

2. **Models**
   - XGBoost: Primary classifier
   - Random Forest: Feature importance + ensemble

3. **Prediction States**
   - `NORMAL`: Healthy cognitive state
   - `ALERT`: Unusual patterns
   - `MODERATE_FATIGUE`: Some fatigue signs
   - `DECISION_FATIGUE`: High cognitive load

## Accuracy

- Target: 85-92% on synthetic data
- Ensemble improves temporal accuracy
- Feature explainability included

