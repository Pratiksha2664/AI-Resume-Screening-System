AI RESUME SCREENING SYSTEM - MCA PROJECT

Frontend: HTML, CSS, JavaScript, Bootstrap
Backend: Python Flask
AI/NLP: Python, TF-IDF + cosine similarity + skill matching
PDF: PyMuPDF
Database: MySQL

SETUP:
1. Install Python and MySQL.
2. Extract this ZIP and open the folder in VS Code.
3. Open database/resume_screening.sql in MySQL Workbench and run it.
4. In app.py replace YOUR_MYSQL_PASSWORD with your MySQL root password.
5. In VS Code terminal: pip install -r requirements.txt
6. Run: python app.py
7. Open http://127.0.0.1:5000

ADMIN:
Register a normal account first. Then run in MySQL:
UPDATE users SET is_admin=1 WHERE email='your-email@example.com';

FLOW:
HR creates a job with required skills. User selects a job and uploads a PDF resume.
Python extracts PDF text, compares it with required skills, calculates a match score,
and saves the result in MySQL. This is an academic, explainable matching system.
