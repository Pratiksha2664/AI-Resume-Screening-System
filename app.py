from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from resume_parser import extract_text_from_pdf
from matcher import calculate_match
import os

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
DB = {
    "host":"localhost",
    "port":2631,
    "user":"root",
    "password":"pratuu26@",
    "database":"resume_screening_db"}

def db(): return mysql.connector.connect(**DB)

@app.route("/")
def home(): return redirect(url_for("login"))

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name=request.form["name"].strip(); email=request.form["email"].strip().lower(); password=request.form["password"]
        conn=db(); cur=conn.cursor(dictionary=True); cur.execute("SELECT id FROM users WHERE email=%s",(email,))
        if cur.fetchone(): flash("Email already registered.","warning")
        else:
            cur.execute("INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",(name,email,generate_password_hash(password))); conn.commit(); flash("Registration successful.","success")
        cur.close(); conn.close(); return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email=request.form["email"].strip().lower(); password=request.form["password"]
        conn=db(); cur=conn.cursor(dictionary=True); cur.execute("SELECT * FROM users WHERE email=%s",(email,)); user=cur.fetchone(); cur.close(); conn.close()
        if user and check_password_hash(user["password"],password):
            session.update(user_id=user["id"],name=user["name"],admin=bool(user["is_admin"])); return redirect(url_for("dashboard"))
        flash("Invalid email or password.","danger")
    return render_template("login.html")

@app.route("/logout")
def logout(): session.clear(); return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session: return redirect(url_for("login"))
    conn=db(); cur=conn.cursor(dictionary=True); cur.execute("SELECT * FROM jobs ORDER BY id DESC"); jobs=cur.fetchall(); cur.close(); conn.close()
    return render_template("dashboard.html",jobs=jobs)

@app.route("/screen/<int:job_id>", methods=["GET","POST"])
def screen(job_id):
    if "user_id" not in session: return redirect(url_for("login"))
    conn=db(); cur=conn.cursor(dictionary=True); cur.execute("SELECT * FROM jobs WHERE id=%s",(job_id,)); job=cur.fetchone()
    if not job: cur.close(); conn.close(); return "Job not found",404
    result=None
    if request.method == "POST":
        file=request.files.get("resume")
        if not file or not file.filename.lower().endswith(".pdf"): flash("Please upload a PDF resume.","danger")
        else:
            filename=secure_filename(f'{session["user_id"]}_{file.filename}'); path=os.path.join(UPLOAD_FOLDER,filename); file.save(path)
            result=calculate_match(extract_text_from_pdf(path),job["required_skills"])
            cur.execute("INSERT INTO screenings(user_id,job_id,resume_filename,match_score,matched_skills,missing_skills) VALUES(%s,%s,%s,%s,%s,%s)",(session["user_id"],job_id,filename,result["score"],", ".join(result["matched"]),", ".join(result["missing"])))
            conn.commit()
    cur.close(); conn.close(); return render_template("screen.html",job=job,result=result)

@app.route("/admin", methods=["GET","POST"])
def admin():
    if not session.get("admin"): return redirect(url_for("dashboard"))
    conn=db(); cur=conn.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute("INSERT INTO jobs(title,company,location,required_skills,description) VALUES(%s,%s,%s,%s,%s)",(request.form["title"],request.form["company"],request.form["location"],request.form["required_skills"],request.form["description"])); conn.commit(); flash("Job added.","success")
    cur.execute("SELECT * FROM jobs ORDER BY id DESC"); jobs=cur.fetchall()
    cur.execute("SELECT s.*,u.name,j.title FROM screenings s JOIN users u ON s.user_id=u.id JOIN jobs j ON s.job_id=j.id ORDER BY s.match_score DESC"); screenings=cur.fetchall()
    cur.close(); conn.close(); return render_template("admin.html",jobs=jobs,screenings=screenings)

if __name__ == "__main__": app.run(debug=True)
