# 📊 SCFDIP Project - Input & Output Explanation

## 🎯 Project Overview

**Smart Cognitive Fatigue & Decision Intelligence Platform (SCFDIP)** - User behavior analyze chesi, cognitive fatigue predict cheyyadam.

---

## 📥 INPUT (System ki ivvadam)

### 1. **User Activity Data** (Main Input)

User app/web lo ela interact chesthunnado, adi collect chestham:

```javascript
{
  user_id: 101,
  timestamp: "2026-01-25 11:05:00",
  app_name: "YouTube",           // App name
  action: "scroll",               // scroll, click, type, swipe, tap
  duration_sec: 45,               // Action duration
  scroll_speed: 1.8,              // Scroll speed (fatigue indicator)
  click_delay_ms: 620,            // Click delay (hesitation = fatigue)
  session_id: "session_101_1234" // Session tracking
}
```

**Real-world lo ela collect chestham:**
- Browser extension (Chrome/Firefox)
- Mobile app tracking
- Desktop application monitoring
- Web analytics integration

### 2. **User Registration/Login**

```javascript
// Register
{
  username: "john_doe",
  email: "john@example.com",
  password: "secure123"
}

// Login
{
  username: "john_doe",
  password: "secure123"
}
```

### 3. **Synthetic Data** (For Training)

ML model train cheyadaniki synthetic data generate chestham:
- 10-100 users
- 30-60 days of activity
- Realistic behavioral patterns
- Fatigue indicators (high switching, long sessions, night usage)

---

## 🔄 PROCESSING (System lo ela process avuthundi)

### Step 1: **Feature Engineering**

Activity logs nunchi features extract chestham:

**Window-based Features:**
- 5-minute window: Switch rate, scroll speed, session length
- 30-minute window: Average patterns
- 1-hour window: Overall behavior

**Lag Features:**
- t-1 hour: Previous hour patterns
- t-2 hour: 2 hours ago
- t-3 hour: 3 hours ago

**Time Features:**
- Hour of day
- Night usage (10 PM - 6 AM)
- Weekend vs weekday

**Session Features:**
- Current session length
- Total apps used
- Average action duration

### Step 2: **ML Model Prediction**

**XGBoost + Random Forest Ensemble:**
- Features analyze chesthundi
- Fatigue state predict chesthundi
- Confidence score calculate chesthundi
- Top contributing factors identify chesthundi

---

## 📤 OUTPUT (System nunchi vastundi)

### 1. **Fatigue Prediction** (Main Output)

```json
{
  "state": "DECISION_FATIGUE",     // NORMAL, ALERT, MODERATE_FATIGUE, DECISION_FATIGUE
  "confidence": 0.87,               // 0.0 to 1.0 (87% confidence)
  "top_factors": [                  // Top 3 contributing factors
    "high_switch_rate",
    "long_session",
    "night_usage"
  ],
  "timestamp": "2026-01-25 11:05:00"
}
```

**States:**
- **NORMAL** ✅ - Healthy cognitive state
- **ALERT** ⚠️ - Unusual patterns detected
- **MODERATE_FATIGUE** 🟡 - Some fatigue signs
- **DECISION_FATIGUE** 🔴 - High cognitive load

### 2. **User Dashboard Output**

**Fatigue Meter:**
- Visual meter (0-100%)
- Current state display
- Confidence percentage
- Top factors list

**Session Timeline:**
- 24-hour activity chart
- State changes over time
- Confidence trends

**Daily Insights:**
- Total activities
- Average session duration
- Apps used
- Active days
- Fatigue distribution

### 3. **Admin Dashboard Output**

**Analytics:**
- Total users count
- Total activities
- Predictions distribution (pie chart)
- Model accuracy metrics

**Model Performance:**
- Accuracy: 85-92%
- Precision, Recall, F1 Score
- Feature importance rankings

### 4. **AI Chatbot Output**

Fatigue state batti suggestions:

```
"Looks like you've been switching apps a lot. 
Want to take a 5-minute reset break?"

Suggestions:
- Break recommendations
- Activity adjustments
- Cognitive load management tips
```

### 5. **ML Ops Output**

**Model Metrics:**
- Training accuracy
- Feature importance
- Drift detection status
- Threshold settings

---

## 🔄 Complete Flow Example

### Input Flow:
```
User Activity → Backend API → Database → ML Service
```

### Processing:
```
Activity Logs → Feature Engineering → ML Models → Prediction
```

### Output Flow:
```
Prediction → Database → WebSocket → Frontend → User Dashboard
```

---

## 📊 Real Example

### INPUT:
```javascript
// User activity logged
{
  user_id: 101,
  app_name: "YouTube",
  action: "scroll",
  scroll_speed: 0.5,        // Slow scrolling (fatigue sign)
  click_delay_ms: 1500,     // High delay (hesitation)
  duration_sec: 120,         // Long duration
  timestamp: "2026-01-25 22:30:00"  // Night time
}
```

### PROCESSING:
```
1. Feature Engineering:
   - 1hour_switch_rate: 4.2 (high)
   - 1hour_avg_scroll_speed: 0.5 (low)
   - 1hour_session_length: 3600 (1 hour)
   - night_usage: true
   - lag_1h_switch_rate: 3.8

2. ML Model Analysis:
   - XGBoost: DECISION_FATIGUE (0.89 confidence)
   - Random Forest: DECISION_FATIGUE (0.85 confidence)
   - Ensemble: DECISION_FATIGUE (0.87 confidence)
```

### OUTPUT:
```json
{
  "state": "DECISION_FATIGUE",
  "confidence": 0.87,
  "top_factors": [
    "high_switch_rate",
    "long_session",
    "night_usage"
  ]
}
```

**Frontend Display:**
- 🔴 Red fatigue meter (87%)
- "Decision Fatigue" state
- Chatbot suggests: "Take a break!"
- Timeline shows fatigue spike

---

## 🎯 Key Points

### Input Sources:
1. **Real-time**: Browser extension, mobile app
2. **Synthetic**: For training and testing
3. **Historical**: Past activity data

### Output Types:
1. **Real-time**: Live fatigue predictions
2. **Historical**: Timeline and trends
3. **Analytics**: Admin insights
4. **Recommendations**: Chatbot suggestions

### Use Cases:
- **User**: Know when to take breaks
- **Admin**: Monitor system health
- **ML Ops**: Improve model accuracy
- **Research**: Understand cognitive patterns

---

## 📈 Data Flow Diagram

```
USER ACTIVITY
    ↓
[Backend API] → [PostgreSQL Database]
    ↓
[ML Service] → [Feature Engineering]
    ↓
[XGBoost + Random Forest]
    ↓
PREDICTION
    ↓
[WebSocket] → [Frontend Dashboard]
    ↓
USER SEES: Fatigue Meter, Timeline, Chatbot
```

---

**Summary:**
- **INPUT**: User activity logs (app usage, scroll speed, click delays, etc.)
- **OUTPUT**: Fatigue predictions (state, confidence, factors) + Dashboard visualizations + Chatbot recommendations

