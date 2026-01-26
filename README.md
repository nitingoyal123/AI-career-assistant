# AI Career Assistant
## Full Stack Project – Setup & Usage Guide

This repository contains a **full-stack web application** with:

- **Backend:** Python (FastAPI)
- **Frontend:** React (npm-based)

Follow the instructions below to run the project locally.

---

### 📁 Project Structure
```
root/
│
├── backend/ # Python backend
│ ├── requirements.txt
│ ├── main.py
│ └── .env
│
├── frontend/ # React frontend
│ ├── package.json
│ └── src/
│
└── README.md
```


---

### 🚀 Backend Setup (Python)

#### 1. Create .env file and set these constants
```
GROQ_API_KEY=your_groq_api_key_here
MODEL_NAME=your_model_name_here
```
#### 2. Run the following Commands
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### 🚀 Frontend Setup (React JS)

#### 2. Run the following Commands
```bash
cd frontend
npm install
npm run dev
```


