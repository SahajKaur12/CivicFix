from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = "civicfix"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)

# USER TABLE
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))

# COMPLAINT TABLE
class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.String(500))
    category = db.Column(db.String(100))
    location = db.Column(db.String(200))
    image = db.Column(db.String(200))
    votes = db.Column(db.Integer, default=0)
    status = db.Column(db.String(50), default="Pending")

@app.route("/")
def home():
    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User(username=username,password=password)
        db.session.add(user)
        db.session.commit()

        return redirect("/")

    return render_template("register.html")

@app.route("/login", methods=["POST"])
def login():

    username = request.form["username"]
    password = request.form["password"]

    user = User.query.filter_by(username=username,password=password).first()

    if user:
        session["user"] = username
        return redirect("/dashboard")

    return "Invalid Login"

@app.route("/dashboard")
def dashboard():

    pothole = Complaint.query.filter_by(category="Pothole").count()
    garbage = Complaint.query.filter_by(category="Garbage").count()
    water = Complaint.query.filter_by(category="Water Leakage").count()
    street = Complaint.query.filter_by(category="Broken Streetlight").count()

    return render_template(
        "dashboard.html",
        pothole=pothole,
        garbage=garbage,
        water=water,
        street=street
    )

@app.route("/report", methods=["GET","POST"])
def report():

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        category = request.form["category"]
        location = request.form["location"]

        file = request.files["image"]
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        complaint = Complaint(
            title=title,
            description=description,
            category=category,
            location=location,
            image=file.filename
        )

        db.session.add(complaint)
        db.session.commit()

        return redirect("/complaints")

    return render_template("report.html")

@app.route("/complaints")
def complaints():

    data = Complaint.query.all()

    return render_template("complaints.html", complaints=data)


@app.route("/admin")
def admin():

    data = Complaint.query.all()

    return render_template("admin.html", complaints=data)

@app.route("/update/<int:id>", methods=["POST"])
def update(id):

    complaint = Complaint.query.get(id)

    complaint.status = request.form["status"]

    db.session.commit()

    return redirect("/admin")

@app.route("/track", methods=["GET","POST"])
def track():

    complaint = None
    error = None

    if request.method == "POST":
        try:
            cid = int(request.form["cid"])   # convert to integer
            complaint = Complaint.query.get(cid)

            if not complaint:
                error = "Complaint not found!"

        except:
            error = "Invalid ID!"

    return render_template("track.html", complaint=complaint, error=error)

@app.route("/map")
def map():

    complaints = Complaint.query.all()

    return render_template("map.html", complaints=complaints)

@app.route("/vote/<int:id>")
def vote(id):

    complaint = Complaint.query.get(id)

    complaint.votes += 1

    db.session.commit()

    return redirect("/complaints")

@app.route("/profile")
def profile():

    username = session.get("user")

    complaints = Complaint.query.all()

    total = len(complaints)

    resolved = len([c for c in complaints if c.status == "Resolved"])

    return render_template(
        "profile.html",
        username=username,
        total=total,
        resolved=resolved
    )

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)