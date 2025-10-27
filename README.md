# 🧩 TaskBoard — Task Management API

TaskBoard is a backend application built with **FastAPI** and **MongoDB**, providing a structured API for managing tasks, categories, and tags with user authentication, JWT security, and email OTP verification.

---

## 🚀 Features

- 🔐 JWT Authentication (Signup, Login, Logout)
- 📧 Email OTP Verification (via Gmail SMTP)
- 🗂️ CRUD Operations for Tasks, Categories, and Tags
- 🧠 MongoDB Integration
- ⚙️ Environment-based configuration with `.env`
- 📦 Paginated API responses
- 🧾 Modular, scalable architecture

---

## 🛠️ Tech Stack

- **Backend:** FastAPI  
- **Database:** MongoDB  
- **ORM/Driver:** Motor  
- **Authentication:** JWT (Simple JWT logic)  
- **Email Service:** Gmail SMTP  
- **Environment Management:** python-dotenv  

---

## ⚙️ Setup Guide

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/taskboard.git
cd taskboard
---------------------------------------------------------------------

# Database Configuration
MONGODB_URI=mongodb://localhost:27017
DB_NAME=taskboard
PAGE_SIZE=10

# Gmail SMTP for sending OTPs
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USERNAME=your_gmail_username
EMAIL_PASSWORD=your_app_password
EMAIL_FROM=your_email@gmail.com
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
----------------------------------------------------------------


▶️ Run the Server

Make sure MongoDB is running locally or remotely, then start the FastAPI server:

uvicorn main:app --reload


Server will be available at:
👉 http://127.0.0.1:8000

📚 API Documentation

Swagger UI: http://127.0.0.1:8000/docs

ReDoc: http://127.0.0.1:8000/redoc

🧱 Project Structure
taskboard/
│
├── background/           # Background job handlers
├── controllers/          # API route controllers
├── entities/             # Entity models and logic
├── repositories/         # Database CRUD logic
├── schemas/              # Pydantic schemas
├── use_cases/            # Application use cases
├── utils/                # Utilities (auth, email, helpers)
├── container.py          # Dependency injection setup
├── main.py               # Application entry point
├── requirements.txt      # Python dependencies
├── .env.example          # Sample environment file
├── .gitignore            # Ignored files
└── project_structure.txt # Reference structure

📫 API Endpoints Overview
Endpoint	Method	Description
/auth/signup	POST	Register a new user
/auth/login	POST	Login user and get JWT token
/auth/logout	POST	Logout user
/tasks	GET/POST	Fetch or create tasks
/tasks/{id}	GET/PUT/DELETE	Manage specific task
/categories	GET/POST	Manage categories
/tags	GET/POST	Manage tags
/otp/send	POST	Send OTP via Gmail SMTP
