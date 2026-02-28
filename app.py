from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "super_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ---------------- DATABASE MODELS ----------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))

class StressRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    sleep = db.Column(db.Integer)
    work = db.Column(db.Integer)
    screen = db.Column(db.Integer)
    anxiety = db.Column(db.Integer)
    mood = db.Column(db.Integer)
    level = db.Column(db.String(20))

class HelpMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    message = db.Column(db.Text)

with app.app_context():
    db.create_all()

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("home.html")

# ---------------- REGISTER ----------------
@app.route('/register', methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        if User.query.filter_by(username=username).first():
            return "Username already exists"

        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for("login"))

    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route('/login', methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session["user"] = username
            return redirect(url_for("dashboard"))

        return "Invalid Credentials"

    return render_template("login.html")

# ---------------- DASHBOARD ----------------
@app.route('/dashboard', methods=["GET","POST"])
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    stress_level = None

    if request.method == "POST":
        sleep = int(request.form["sleep"])
        work = int(request.form["work"])
        screen = int(request.form["screen"])
        anxiety = int(request.form["anxiety"])
        mood = int(request.form["mood"])

        score = anxiety*2 + screen + work - sleep - mood

        if score <= 5:
            stress_level = "Low"
        elif score <= 10:
            stress_level = "Moderate"
        else:
            stress_level = "High"

        record = StressRecord(
            username=session["user"],
            sleep=sleep,
            work=work,
            screen=screen,
            anxiety=anxiety,
            mood=mood,
            level=stress_level
        )

        db.session.add(record)
        db.session.commit()

    return render_template("dashboard.html",
                           username=session["user"],
                           stress_level=stress_level)

# ---------------- HELP ----------------
@app.route('/help', methods=["GET","POST"])
def help_page():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        msg = request.form["message"]
        new_msg = HelpMessage(username=session["user"], message=msg)
        db.session.add(new_msg)
        db.session.commit()
        return "Message sent to admin"

    return render_template("help.html")

# ---------------- ADMIN LOGIN ----------------
@app.route('/admin', methods=["GET","POST"])
def admin_login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin123":
            session["admin"] = True
            return redirect(url_for("admin_panel"))
        return "Invalid Admin Credentials"

    return render_template("admin_login.html")

# ---------------- ADMIN PANEL ----------------
@app.route('/admin_panel')
def admin_panel():
    if "admin" not in session:
        return redirect(url_for("admin_login"))

    users = User.query.all()
    stress = StressRecord.query.all()
    messages = HelpMessage.query.all()

    return render_template("admin_panel.html",
                           users=users,
                           stress=stress,
                           messages=messages)

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run()