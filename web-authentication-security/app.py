from flask import Flask, render_template, request, redirect, session, g, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
import requests
import csv
from flask import make_response
import time
import random

failed_attempts = {}
blocked_until = {}
app = Flask(__name__)


# =========================
# CONFIG
# =========================

app.secret_key = "CyberSecSecret2026"

DATABASE = "database.db"
UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# =========================
# DATABASE
# =========================

def get_db():

    if "db" not in g:

        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row

    return g.db


@app.teardown_appcontext
def close_db(e=None):

    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():

    db = get_db()

    db.execute("""
    CREATE TABLE IF NOT EXISTS users(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT UNIQUE,
        password TEXT,

        is_admin INTEGER DEFAULT 0
    )
    """)

    db.execute("""
    CREATE TABLE IF NOT EXISTS logs(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT,
        action TEXT
    )
    """)

    db.execute("""

CREATE TABLE IF NOT EXISTS scans(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    username TEXT,

    scan_type TEXT,

    target TEXT,

    result TEXT

)

""")

    db.commit()


with app.app_context():
    init_db()

# =========================
# TRANSLATION
# =========================

translations = {

    "en": {

        "home": "Home",
        "login": "Login",
        "register": "Register",
        "logout": "Logout",
        "dashboard": "Dashboard",
        "upload": "Scan File",
        "scan": "Scan URL",
        "admin": "Admin",
        "portfolio": "Portfolio",
        "hero_title":
        "Secure The Digital World",
        "forgot_password": "Forgot Password?",

        "title": "Cybersecurity Portfolio 🔥",
        "login_title": "Secure Your Digital World",
        "login_desc": "Advanced cyber security dashboard for monitoring threats, scanning suspicious links, analyzing uploaded files, and managing system security in real time.",
        
        "hero_desc":
        "Advanced cyber security platform for scanning files, analyzing URLs, monitoring threats and protecting systems in real time.",

        "exists": "Username already exists",
        "wrong": "Wrong username or password",
        "get_started":
        "Get Started",

        "open_dashboard":
        "Open Dashboard",

        "protected_users":
        "Protected Users",

        "username": "Username",
        "password": "Password",
        "admin_code": "Admin Code",

        "portfolio": "Portfolio",
        "tamer_portfolio": "Tamer Portfolio",
        "cyber_security_developer": "Cyber Security Developer",
        "flask_web_developer": "Flask Web Developer",

        "blocked_attacks":
        "Blocked Attacks",

        "threat_detection":
        "Threat Detection",

        "live_monitoring":
        "Live Monitoring",

        "smart_analysis":
        "Smart Analysis",

        "file_scanner":
        "File Scanner",
        "drag_drop_file": "Drag & Drop File Here",
        "choose_file": "Choose File",


        "url_scanner":
        "URL Scanner",
        "scan_url": "Scan URL",

        "users":
        "Users",
        "success_logins":
        "Successful Logins",
        "failed_logins":
        "Failed Logins",

        "welcome":
        "Welcome",

        "developer":
        "Developer",

        "about_project":
        "About Project",

        "project_desc":
        "Modern cyber security platform developed by Tamer for advanced authentication and threat monitoring.",

        "copyright":
        "Developed by Tamer © 2026"

    },

    "ar": {

        "home": "الرئيسية",
        "login": "تسجيل الدخول",
        "register": "إنشاء حساب",
        "logout": "تسجيل الخروج",
        "dashboard": "لوحة التحكم",
        "upload": "فحص ملف",
        "scan": "فحص رابط",
        "admin": "الإدارة",
        "portfolio": "أعمالي",
        "forgot_password": "نسيت كلمة المرور?",

        "title": "محفظة الأمن السيبراني 🔥",
            "login_title": "أمن عالمك الرقمي",
            "login_desc": "لوحة تحكم أمن سيبراني متطورة لمراقبة التهديدات، فحص الروابط المشبوهة، تحليل الملفات المرفوعة، وإدارة أمان النظام في الوقت الحقيقي.",

        "hero_title":
        "حماية العالم الرقمي",

        "hero_desc":
        "منصة أمن سيبراني متطورة لفحص الملفات وتحليل الروابط ومراقبة التهديدات وحماية الأنظمة بشكل مباشر.",

        "exists": "اسم المستخدم موجود مسبقاً",
        "wrong": "اسم المستخدم أو كلمة المرور خاطئة",
        "get_started":
        "ابدأ الآن",

        "open_dashboard":
        "فتح لوحة التحكم",

        "protected_users":
        "المستخدمون المحميون",

        "username": "اسم المستخدم",
        "password": "كلمة المرور",
        "admin_code": "كود المدير",

        "portfolio": "أعمالي",
        "tamer_portfolio": "اعمال تامر",
        "cyber_security_developer": "مطور أمن سيبراني",
        "flask_web_developer": "مطور ويب Flask",

        "blocked_attacks":
        "الهجمات المحظورة",

        "threat_detection":
        "كشف التهديدات",

        "live_monitoring":
        "المراقبة المباشرة",

        "smart_analysis":
        "التحليل الذكي",

        "file_scanner":
        "فحص الملفات",
        "drag_drop_file": "اسحب وأفلت الملف هنا",
        "choose_file": "اختر ملف",

        "url_scanner":
        "فحص الروابط",
        "scan_url": "فحص الرابط",

        "users":
        "المستخدمون",
        "success_logins":
        "تسجيلات الدخول الناجحة",
        "failed_logins":
        "تسجيلات الدخول الفاشلة",

        "welcome":
        "مرحباً",

        "developer":
        "المطور",

        "about_project":
        "حول المشروع",

        "project_desc":
        "منصة أمن سيبراني حديثة تم تطويرها بواسطة تامر لأنظمة الحماية والمراقبة المتقدمة.",

        "copyright":
        "تم التطوير بواسطة تامر © 2026"

    }

}

def get_lang():
    return session.get("lang", "en")

# =========================
# LANGUAGE
# =========================

@app.route("/toggle_lang")
def toggle_lang():

    if get_lang() == "en":
        session["lang"] = "ar"
    else:
        session["lang"] = "en"

    return redirect(request.referrer or "/")

# =========================
# LANDING PAGE
# =========================

@app.route("/")
def landing():

    return render_template(

        "landing.html",

        t=translations[get_lang()],
        lang=get_lang()
    )

# =========================
# HOME PAGE
# =========================

@app.route("/home")
def home():

    if "user" not in session:
        return redirect("/login")

    return render_template(

        "home.html",

        user=session.get("user"),

        t=translations[get_lang()],
        lang=get_lang()
    )

# =========================
# REGISTER
# =========================

@app.route("/register", methods=["GET", "POST"])
def register():

    error = None

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:

            error = "Missing fields"

        else:

            db = get_db()

            try:

                db.execute(

                    "INSERT INTO users(username,password) VALUES(?,?)",

                    (
                        username,
                        generate_password_hash(password)
                    )
                )

                db.execute(

                    "INSERT INTO logs(username,action) VALUES(?,?)",

                    (username, "registered")
                )

                db.commit()

                verification_code = random.randint(100000, 999999)

                session["verify_code"] = str(verification_code)

                print("Verification Code:", verification_code)

                return redirect("/login")

            except sqlite3.IntegrityError:

                error = translations[get_lang()]["exists"]

    return render_template(

        "register.html",

        error=error,

        t=translations[get_lang()],
        lang=get_lang()
    )


# =========================
# LOGIN
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():

    error = None
    captcha_question = None

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        ip = request.remote_addr
        current_time = time.time()

        if ip not in failed_attempts:
            failed_attempts[ip] = 0

        if ip in blocked_until:

            if current_time < blocked_until[ip]:

                remaining = int(blocked_until[ip] - current_time)

                return render_template(
                    "login.html",
                    blocked=True,
                    remaining=remaining,
                    error="Too many attempts",
                    t=translations[get_lang()],
                    lang=get_lang()
                )

            else:
                blocked_until.pop(ip)
                failed_attempts[ip] = 0

        db = get_db()

        user = db.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()

        if failed_attempts[ip] >= 5:

            if "captcha_answer" not in session:

                num1 = random.randint(1, 10)
                num2 = random.randint(1, 10)

                session["captcha_answer"] = str(num1 + num2)
                session["captcha_question"] = f"{num1} + {num2}"

            captcha_question = session["captcha_question"]

            captcha = request.form.get("captcha")

            if captcha != session["captcha_answer"]:

                return render_template(
                    "login.html",
                    error="Wrong captcha",
                    captcha_question=captcha_question,
                    t=translations[get_lang()],
                    lang=get_lang()
                )

        if user and check_password_hash(user["password"], password):

            failed_attempts[ip] = 0

            session["user"] = username
            session["is_admin"] = user["is_admin"]
            session["device"] = request.user_agent.string

            db.execute(
                "INSERT INTO logs(username,action) VALUES(?,?)",
                (username, "login success")
            )

            db.commit()

            return redirect("/home")

        else:

            failed_attempts[ip] += 1

            if failed_attempts[ip] >= 5:
                blocked_until[ip] = time.time() + 60

            db.execute(
                "INSERT INTO logs(username,action) VALUES(?,?)",
                (username, "login failed")
            )

            db.commit()

            error = translations[get_lang()]["wrong"]

    return render_template(
        "login.html",
        error=error,
        captcha_question=captcha_question,
        t=translations[get_lang()],
        lang=get_lang()
    )
# =========================
# LOGOUT
# =========================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

# =========================
# DASHBOARD
# =========================

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    db = get_db()

    users = db.execute(
    "SELECT COUNT(*) FROM users"
).fetchone()[0]

    success = db.execute(
    "SELECT COUNT(*) FROM logs WHERE action='login success'"
).fetchone()[0]

    failed = db.execute(
    "SELECT COUNT(*) FROM logs WHERE action='login failed'"
).fetchone()[0]

    threats = db.execute("""
    SELECT *
    FROM logs
    WHERE action LIKE '%failed%'
    ORDER BY id DESC
    LIMIT 10
""").fetchall()

    return render_template(
    "dashboard.html",
    users=users,
    success=success,
    failed=failed,
    threats=threats,
    t=translations[get_lang()],
    lang=get_lang()
)

# =========================
# ADMIN
# =========================

@app.route("/admin")
def admin():

    if not session.get("is_admin"):
        return redirect("/home")

    db = get_db()

    logs = db.execute("""

        SELECT logs.*, users.is_admin
        FROM logs
        LEFT JOIN users
        ON logs.username = users.username

        ORDER BY logs.id DESC

    """).fetchall()

    total_logs = db.execute(
        "SELECT COUNT(*) FROM logs"
    ).fetchone()[0]

    success_logs = db.execute(
        "SELECT COUNT(*) FROM logs WHERE action='login success'"
    ).fetchone()[0]

    failed_logs = db.execute(
        "SELECT COUNT(*) FROM logs WHERE action='login failed'"
    ).fetchone()[0]

    return render_template(

        "admin.html",

        logs=logs,

        total_logs=total_logs,
        success_logs=success_logs,
        failed_logs=failed_logs,

        t=translations[get_lang()],
        lang=get_lang()
    )

# =========================
# FILE SCAN
# =========================

@app.route("/upload", methods=["GET", "POST"])
def upload():

    if "user" not in session:
        return redirect("/login")

    result = None
    percentage = 0

    if request.method == "POST":

        file = request.files.get("file")

        if not file or file.filename == "":
            result = "❌ No file selected"

        else:

            filename = file.filename.lower()

            path = os.path.join(
                UPLOAD_FOLDER,
                filename
            )

            file.save(path)

            try:

                with open(
                    path,
                    encoding="utf-8",
                    errors="ignore"
                ) as f:

                    content = f.read().lower()

                score = 0

                dangerous_extensions = [
                    ".exe",
                    ".bat",
                    ".vbs",
                    ".ps1",
                    ".scr",
                    ".cmd"
                ]

                dangerous_keywords = [
                    "eval(",
                    "document.cookie",
                    "<script>",
                    "onerror=",
                    "onload=",
                    "javascript:",
                    "window.location",
                    "base64",
                    "' or 1=1",
                    "drop table",
                    "bitcoin giveaway",
                    "verify account",
                    "free money",
                    "powershell",
                    "cmd.exe"
                ]

                ai_patterns = [
                    "trojan",
                    "keylogger",
                    "ransomware",
                    "malware",
                    "backdoor",
                    "payload"
                ]

                for pattern in ai_patterns:
                    if pattern in content:
                        score += 2

                for ext in dangerous_extensions:
                    if filename.endswith(ext):
                        score += 3

                for word in dangerous_keywords:
                    if word in content:
                        score += 1

                percentage = min(score * 15, 100)

                if score >= 6:
                    result = "⚠️ High Risk File Detected"

                elif score >= 3:
                    result = "⚠️ Suspicious Patterns Detected"

                else:
                    result = "✅ No Suspicious Patterns Detected"

            except Exception as e:

                result = f"❌ Scan Error: {e}"

            db = get_db()

            db.execute(
                "INSERT INTO scans(username,scan_type,target,result) VALUES(?,?,?,?)",
                (
                    session["user"],
                    "File",
                    filename,
                    result
                )
            )

            db.commit()

    return render_template(
        "upload.html",
        result=result,
        percentage=percentage,
        t=translations[get_lang()],
        lang=get_lang()
    )
# =========================
# URL SCAN
# =========================

@app.route("/scan_url", methods=["GET", "POST"])
def scan_url():


    if "user" not in session:
        return redirect("/login")

    result = None

    if request.method == "POST":

        url = request.form.get("url")

    try:

        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        r = requests.get(
            url,
            timeout=3,
            headers=headers
        )

        content = r.text.lower()

        score = 0

        dangerous_keywords = [
            "eval(",
            "document.cookie",
            "<script>",
            "onerror=",
            "onload=",
            "javascript:",
            "window.location",
            "base64",
            "' or 1=1",
            "drop table",
            "bitcoin giveaway",
            "verify account",
            "free money",
            "phishing",
            "hacked"
        ]

        for word in dangerous_keywords:
            if word in content:
                score += 1

        if not url.startswith("https://"):
            score += 2

        if score >= 6:
            result = "⚠️ High Risk Website"

        elif score >= 3:
            result = "⚠️ Suspicious Website Content"

        else:
            result = "✅ No Suspicious Patterns Detected"

    except requests.exceptions.Timeout:
        result = "❌ Request Timeout"

    except requests.exceptions.ConnectionError:
        result = "❌ Connection Error"

    except Exception as e:
        result = f"❌ Error: {e}"

    db = get_db()

    db.execute(
        "INSERT INTO scans(username,scan_type,target,result) VALUES(?,?,?,?)",
        (
            session["user"],
            "URL",
            url,
            result
        )
    )

    db.commit()

    return render_template(
            "scan_url.html",
            result=result,
            t=translations[get_lang()],
            lang=get_lang()
)

@app.route("/portfolio")
def portfolio():

    if "user" not in session:
        return redirect("/login")

    return render_template(
        "portfolio.html",
        t=translations[get_lang()],
        lang=get_lang()
    )
# =========================
# API STATS
# =========================

@app.route("/api/stats")
def stats():

    db = get_db()

    try:

        success = db.execute(
            "SELECT COUNT(*) FROM logs WHERE action=?",
            ("login success",)
        ).fetchone()[0]

        failed = db.execute(
            "SELECT COUNT(*) FROM logs WHERE action=?",
            ("login failed",)
        ).fetchone()[0]

        users = db.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

    except:
        success = 0
        failed = 0
        users = 0

    return jsonify({
        "success": success,
        "failed": failed,
        "users": users
    })

# =========================
# FORGOT PASSWORD
# =========================

@app.route("/forgot_password", methods=["GET", "POST"])
def forgot_password():

    error = None
    success = None

    if request.method == "POST":

        username = request.form.get("username")
        new_password = request.form.get("password")
        secret = request.form.get("secret")

        if secret != "REST555":

            error = "Invalid Security Code"

        else:

            db = get_db()

            user = db.execute(

                "SELECT * FROM users WHERE username=?",

                (username,)
            ).fetchone()

            if user:

                db.execute(

                    "UPDATE users SET password=? WHERE username=?",

                    (
                        generate_password_hash(new_password),
                        username
                    )
                )

                db.commit()

                success = "Password updated successfully"

            else:

                error = "User not found"

    return render_template(

        "forgot_password.html",

        error=error,
        success=success,

        t=translations[get_lang()],
        lang=get_lang()
    )

@app.route("/profile")
def profile():

    if "user" not in session:
        return redirect("/login")

    db = get_db()

    scans = db.execute(

        "SELECT COUNT(*) FROM scans WHERE username=?",

        (session["user"],)

    ).fetchone()[0]

    logins = db.execute(

        "SELECT COUNT(*) FROM logs WHERE username=? AND action='login success'",

        (session["user"],)

    ).fetchone()[0]

    return render_template(

        "profile.html",

        scans=scans,
        logins=logins,

        t=translations[get_lang()],
        lang=get_lang()
    )

@app.route("/history")
def history():

    if "user" not in session:
        return redirect("/login")

    db = get_db()

    scans = db.execute(

        "SELECT * FROM scans WHERE username=? ORDER BY id DESC",

        (session["user"],)

    ).fetchall()

    return render_template(

        "history.html",

        scans=scans,

        t=translations[get_lang()],
        lang=get_lang()
    )

@app.route("/export_logs")
def export_logs():

    if not session.get("is_admin"):
        return redirect("/home")

    db = get_db()

    logs = db.execute(

        "SELECT * FROM logs"

    ).fetchall()

    response = make_response()

    response.headers["Content-Disposition"] = "attachment; filename=logs.csv"

    response.headers["Content-type"] = "text/csv"

    writer = csv.writer(response.stream)

    writer.writerow(["Username", "Action"])

    for log in logs:

        writer.writerow([

            log["username"],
            log["action"]

        ])

    return response


@app.route("/verify", methods=["GET", "POST"])
def verify():

    error = None

    if request.method == "POST":

        code = request.form.get("code")

        if code == session.get("verify_code"):

            session["verified"] = True

            return redirect("/login")

        else:

            error = "Wrong Code"

    return render_template(

        "verify.html",

        error=error,

        t=translations[get_lang()],
        lang=get_lang()
    )

@app.route("/chart_data")
def chart_data():

    db = get_db()

    scans = db.execute("""

        SELECT scan_type, COUNT(*) as total
        FROM scans
        GROUP BY scan_type

    """).fetchall()

    return jsonify({

        "labels":[x["scan_type"] for x in scans],

        "values":[x["total"] for x in scans]

    })

@app.route("/delete_user/<int:id>")
def delete_user(id):

    if not session.get("is_admin"):
        return redirect("/home")

    db = get_db()

    db.execute(

        "DELETE FROM users WHERE id=?",

        (id,)
    )

    db.commit()

    return redirect("/admin")

# =========================
# RUN
# =========================

if __name__ == "__main__":
    app.run(debug=True)