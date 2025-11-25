from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Campaign(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(255))
    body = db.Column(db.Text)
    created_at = db.Column(db.String(50))

class Target(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    campaign_id = db.Column(db.Integer)
    email = db.Column(db.String(255))
    clicked = db.Column(db.Boolean, default=False)
    submitted = db.Column(db.Boolean, default=False)
    clicked_at = db.Column(db.String(50))
    submitted_at = db.Column(db.String(50))
