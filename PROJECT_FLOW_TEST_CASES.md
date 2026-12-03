# PROJECT FLOW TEST CASES - SCFDIP

This document outlines the high-level flow-based test cases for the **Smart Cognitive Fatigue & Decision Intelligence Platform (SCFDIP)**. These cases focus on user interaction flows, inputs, outputs, and screen transitions.

---

## 1. Authentication Flows

### TC-01: User Login Flow
*   **Test Case Name**: Successful Login
*   **Input/Trigger**: 
    *   Username: `valid_user`
    *   Password: `valid_password`
    *   Click "Login" button.
*   **Action/Process**: System validates credentials against the database.
*   **Expected Output**: "Login successful! Redirecting..." success message is displayed.
*   **Next Screen/Flow**: User is redirected to the **User Dashboard** (`/user`).

### TC-02: User Registration Flow
*   **Test Case Name**: New User Registration
*   **Input/Trigger**: 
    *   Email: `newuser@example.com`
    *   Username: `new_user`
    *   Password: `strong_password123`
    *   Click "Register" button.
*   **Action/Process**: System creates a new user record and sets up authentication tokens.
*   **Expected Output**: "Registration successful! Redirecting..." success message is displayed.
*   **Next Screen/Flow**: User is redirected to the **User Dashboard** (`/user`).

---

## 2. User Dashboard Flows

### TC-03: Fatigue Monitoring Flow
*   **Test Case Name**: Real-time Fatigue Update
*   **Input/Trigger**: Continuous user interaction logged via Browser Extension.
*   **Action/Process**: Frontend receives a Socket.IO event `prediction-update` with fatigue state data.
*   **Expected Output**: The **Fatigue Meter** gauge updates dynamically (e.g., from "Normal" to "Moderate").
*   **Next Screen/Flow**: Remains on **User Dashboard**; UI elements reflect updated prediction.

### TC-04: Daily Insights Refresh Flow
*   **Test Case Name**: Refresh Activity Stats
*   **Input/Trigger**: Click the **"Refresh"** icon/button in the User Dashboard.
*   **Action/Process**: Frontend triggers `loadPrediction` and refreshes `DailyInsights` component tokens.
*   **Expected Output**: Refresh spinner animates; "Apps Used", "Activity Count", and "Fatigue Distribution" charts update with latest data.
*   **Next Screen/Flow**: UI refreshes data in place on **User Dashboard**.

---

## 3. Admin & ML Ops Flows

### TC-05: Admin Analytics View Flow
*   **Test Case Name**: View Platform-wide Stats
*   **Input/Trigger**: Admin user navigates to **Admin Dashboard**.
*   **Action/Process**: System fetches aggregate analytics (Total Users, Total Activities, Model Metrics).
*   **Expected Output**: Dashboard displays cards with "Total Users", "Model Accuracy", and "Predictions Distribution" pie chart.
*   **Next Screen/Flow**: Displays **Admin Analytics** page.

### TC-06: Model Retraining Flow
*   **Test Case Name**: Initiate Model Retrain
*   **Input/Trigger**: Admin/ML user clicks **"Retrain Model"** in the ML Ops Portal.
*   **Action/Process**: Frontend sends POST request to `/api/admin/retrain`.
*   **Expected Output**: "Initiating model retraining..." status appears, followed by "Model retrained successfully!".
*   **Next Screen/Flow**: Status message updates on **ML Ops Portal**.

---

## 4. Browser Extension Flow

### TC-07: Activity Tracking Flow
*   **Test Case Name**: Automatic Website Tracking
*   **Input/Trigger**: User opens `youtube.com` in a browser tab.
*   **Action/Process**: 
    1. Extension detects domain change.
    2. Background script maps `youtube.com` to "YouTube".
    3. Extension sends POST request to `/api/activities` every 15 seconds.
*   **Expected Output**: Console log in background script shows "✅ Logged activity: YouTube".
*   **Next Screen/Flow**: Activity is stored in backend; visible in **Daily Insights** on next portal refresh.

---

## 5. Screen Flow Summary (High-Level)

| Origin Screen | Action | Input | Target Screen |
| :--- | :--- | :--- | :--- |
| Login Page | Click "Register" link | Toggle State | Registration Form (Same Page) |
| Registration Page | Click "Login" link | Toggle State | Login Form (Same Page) |
| Login/Reg Page | Click "Submit" | Credentials | User Dashboard |
| Navbar | Click "Logout" | - | Login Page |
| User Dashboard | Auto-Update | Extension Data | User Dashboard (Refreshed State) |
| User Dashboard | Click "Admin" (if Admin) | Navigation | Admin Dashboard |
| Admin Dashboard | Click "ML Ops" | Navigation | ML Ops Portal |
