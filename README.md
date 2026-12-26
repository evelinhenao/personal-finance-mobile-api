# Personal Finance Mobile

A personal finance application designed to help users manage their income, expenses, and financial activity through a structured and accessible platform.

## Project Overview

Personal Finance Mobile is a personal finance management project focused on providing tools to organize financial transactions and generate useful financial summaries.

The project currently includes a REST API backend built with Python and FastAPI, using SQLite as its database.

## Technologies

- **Python** – Backend programming language.
- **FastAPI** – REST API framework.
- **SQLAlchemy** – Database ORM.
- **SQLite** – Relational database.
- **Pydantic** – Data validation.
- **Git & GitHub** – Version control and project collaboration.

## Current Features

- Create, retrieve, update, and delete financial transactions.
- Manage income and expense categories.
- Filter transactions by type, currency, and date.
- Generate financial summaries.
- Generate monthly financial summaries.
- Analyze expenses by category.
- Support for COP and USD currencies.
- Automatic creation of default categories.

## Project Structure

```text
personal-finance-mobile/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── tests/
│   └── requirements.txt
│
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/evelinhenao/personal-finance-mobile-api.git
cd personal-finance-mobile
```

### 2. Navigate to the backend

```bash
cd backend
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the API

```bash
python -m uvicorn app.main:app --reload
```

### 7. Access the API documentation

Open your browser:

```text
http://127.0.0.1:8000/docs
```

## Planned Features

- Mobile application for Android and iOS.
- Budget management.
- Savings goals.
- Financial charts and statistics.
- Payment reminders.
- Export financial reports to Excel and PDF.
- Expanded multi-currency support.

## Project Status

**Backend Development – In Progress**

This project is being developed as a practical software engineering project, with a focus on backend development, API design, database management, and clean code organization.

## Author

Developed as a personal software development project.