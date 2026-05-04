# Qatar Foundation Admin Portal – Opportunity Management System

## 📌 Project Overview
This project is a backend-driven Admin Portal developed using **Python Flask**. It enables administrators to securely manage opportunities with full authentication and CRUD functionality. The system ensures proper session handling, data persistence, and user-specific data access.

---

## 🚀 Features

### 🔐 Authentication System
- Admin Signup with validation
- Secure Login with session management
- Forgot Password (reset link generation with expiry)
- Password validation (minimum length, match check)
- Generic error messages for security

---

### 📊 Opportunity Management
- View all opportunities created by the logged-in admin
- Add new opportunities with validation
- Edit existing opportunities
- Delete opportunities with confirmation
- View detailed information of each opportunity

---

### 🔒 Security Features
- User-specific data isolation (admins cannot see others' data)
- Session handling with “Remember Me” functionality
- Password reset link expiry (1 hour)
- No sensitive information exposure in errors

---

### 💾 Data Handling
- All data stored in database (no hardcoding)
- Data persists after logout/login
- Real-time updates without page refresh

---

## 🛠️ Tech Stack

- **Backend:** Python, Flask  
- **Database:** SQLite / MySQL (based on implementation)  
- **Frontend:** Pre-built UI (provided, unchanged)  
- **Authentication:** Session-based authentication  

---

## 📂 Project Structure

├── app.py
├── routes/
├── models/
├── templates/
├── static/
├── database/
└── requirements.txt


---

---

## ⚙️ Installation & Setup

### 1️⃣ Clone Repository
```bash
git clone https://github.com/Manoj-B-S/Admin-Portal-for-Opportunity-Management-using-Python-Flask.git
cd Admin-Portal-for-Opportunity-Management-using-Python-Flask

```
---
###2️⃣ Create Virtual Environment
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate  # Mac/Linux
---
###3️⃣ Install Dependencies
pip install -r requirements.txt
---
###4️⃣ Run Application
python app.py
###5️⃣ Open in Browser
http://127.0.0.1:5000/
---
###📸 Output Screenshots
🔹 Login Page

🔹 Signup Page

🔹 Dashboard

🔹 Add Opportunity

🔹 Opportunity Details

🔹 Edit Opportunity

🎯 Key Highlights
Built backend logic without modifying UI
Implemented secure authentication system
Designed scalable CRUD architecture
Ensured proper validation and error handling
Followed real-world admin dashboard workflow
📌 Future Enhancements
Email integration for password reset
JWT authentication
Role-based access control
API integration for frontend frameworks (React)
