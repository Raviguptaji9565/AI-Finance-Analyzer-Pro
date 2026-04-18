# AI Finance Analyzer Pro

Professional Streamlit app for finance tracking, smart insights, anomaly detection, budgeting, and INR-based reporting.

## Features

- 📊 Dashboard with expense category and monthly trend
- 🧠 Smart Financial Insights
- 🚨 Anomaly Detection (high-spend days)
- 🛡️ Budget Guard (usage, remaining, status)
- 🇮🇳 Indian Rupee (₹) formatting
- 👨‍💻 Developed by Ravi Gupta

## Project Structure

- `app.py` – Main Streamlit app
- `requirements.txt` – Runtime dependencies
- `requirements-dev.txt` – Dev/testing dependencies (optional)
- `.gitignore` – Ignore local/secret/generated files

## Setup (Windows PowerShell)

1. Open terminal in project folder:  
   `cd "c:\Users\Hp\OneDrive\Documents\Desktop\ai-finance-analyzer"`

2. Create virtual environment:  
   `python -m venv .venv`

3. Activate virtual environment:  
   `.venv\Scripts\Activate.ps1`

4. Install dependencies:  
   `pip install -r requirements.txt`

5. Run app:  
   `streamlit run app.py`

## Optional Dev Setup

Install dev packages:  
`pip install -r requirements-dev.txt`

Run tests (if added):  
`pytest`

## Notes

- If uploaded CSV has different column names, map them from the sidebar.
- If app shows errors, copy full traceback from terminal and debug quickly.
