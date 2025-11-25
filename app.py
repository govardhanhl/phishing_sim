from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from database import db, Campaign, Target
from email_sender import send_email
import config
import uuid

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{config.SQLITE_DB}"

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route("/")
def index():
    campaigns = Campaign.query.all()
    return render_template("index.html", campaigns=campaigns)

# ---- Create Campaign ----
@app.route("/create", methods=["GET", "POST"])
def create_campaign():
    if request.method == "POST":
        subject = request.form["subject"]
        body = request.form["body"]
        targets = request.form["targets"].split(",")

        c = Campaign(subject=subject, body=body, created_at=str(datetime.now()))
        db.session.add(c)
        db.session.commit()

        for email in targets:
            link = f"http://127.0.0.1:5000/phish/{uuid.uuid4()}/{c.id}"
            phish_body = body.replace("{{link}}", link)

            send_email(email.strip(), subject, phish_body)

            entry = Target(campaign_id=c.id, email=email.strip())
            db.session.add(entry)

        db.session.commit()

        return redirect("/")
    return render_template("create_campaign.html")

# ---- Phishing Link ----
@app.route("/phish/<token>/<cid>")
def phish_page(token, cid):
    t = Target.query.filter_by(campaign_id=cid).first()
    t.clicked = True
    t.clicked_at = str(datetime.now())
    db.session.commit()
    return render_template("phishing_page.html", cid=cid)

# ---- Fake Login Submission ----
@app.route("/submit_login/<cid>", methods=["POST"])
def submit_login(cid):
    t = Target.query.filter_by(campaign_id=cid).first()
    t.submitted = True
    t.submitted_at = str(datetime.now())
    db.session.commit()
    return render_template("awareness.html")

# ---- Dashboard ----
@app.route("/dashboard/<cid>")
def dashboard(cid):
    targets = Target.query.filter_by(campaign_id=cid).all()
    total = len(targets)
    clicked = sum(1 for t in targets if t.clicked)
    submitted = sum(1 for t in targets if t.submitted)

    return render_template("dashboard.html",
                           total=total,
                           clicked=clicked,
                           submitted=submitted)
    
app.run(port=5000, debug=True)
