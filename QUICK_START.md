# ⚡ Quick Start Guide

## 1. Install Everything (One Command)

```bash
npm run install:all
```

## 2. Setup Database

```bash
# Create database in PostgreSQL
createdb scfdip

# Or via psql:
psql -U postgres
CREATE DATABASE scfdip;
\q

# Run migrations
cd backend
npm run db:migrate
```

## 3. Configure Environment

**Backend** (`backend/.env`):
```env
PORT=5000
DB_HOST=localhost
DB_PORT=5432
DB_NAME=scfdip
DB_USER=postgres
DB_PASSWORD=your_password
JWT_SECRET=your-secret-key-here
ML_SERVICE_URL=http://localhost:5001
CORS_ORIGIN=http://localhost:5173
```

**ML Service** (`ml-service/.env`):
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=scfdip
DB_USER=postgres
DB_PASSWORD=your_password
ML_SERVICE_PORT=5001
```

## 4. Generate Data & Train Model

```bash
cd ml-service
python generate_synthetic_data.py
```

## 5. Start All Services

**Terminal 1 - Backend:**
```bash
cd backend
npm run dev
```

**Terminal 2 - ML Service:**
```bash
cd ml-service
python app.py
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm run dev
```

## 6. Create Admin User

```bash
cd backend
node scripts/create_admin.js admin admin@example.com admin123
```

## 7. Access Application

- **User Portal**: http://localhost:5173/user
- **Admin Portal**: http://localhost:5173/admin  
- **ML Ops**: http://localhost:5173/ml-ops

## Login Credentials

Use the admin user you just created, or register a new user via the login page.

## 🎯 Key URLs

- Frontend: http://localhost:5173
- Backend API: http://localhost:5000/api
- ML Service: http://localhost:5001/api

## 🔧 Troubleshooting

**Port already in use?**
- Change ports in `.env` files

**Database connection failed?**
- Check PostgreSQL is running
- Verify credentials in `.env`

**ML service errors?**
- Check Python version: `python --version` (needs 3.9+)
- Install dependencies: `pip install -r ml-service/requirements.txt`

**Frontend build errors?**
- Delete `node_modules` and reinstall
- Check Node.js version: `node --version` (needs 18+)

## 📚 Next Steps

1. Explore User Portal - See fatigue predictions
2. Check Admin Portal - View analytics
3. Try ML Ops - Retrain model
4. Generate more data - Better model accuracy

---

**Happy Coding! 🚀**

