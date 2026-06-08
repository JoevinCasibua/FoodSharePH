from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(50), nullable=False) # 'donor' or 'recipient'
    org_name = db.Column(db.String(120), nullable=False)
    address = db.Column(db.String(255))
    lat = db.Column(db.Float)
    lng = db.Column(db.Float)
    is_approved = db.Column(db.Boolean, default=False)
    
    # Relationships
    inventory = db.relationship('InventoryItem', backref='owner', lazy=True, cascade="all, delete-orphan")
    donations_made = db.relationship('Donation', foreign_keys='Donation.donor_id', backref='donor', lazy=True, cascade="all, delete-orphan")
    donations_received = db.relationship('Donation', foreign_keys='Donation.recipient_id', backref='recipient', lazy=True, cascade="all, delete-orphan")
    food_requests = db.relationship('FoodRequest', backref='requester', lazy=True, cascade="all, delete-orphan")

class FoodRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(255), nullable=False)
    quantity_needed = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(50), default='pending_admin') # pending_admin, pending_donor, fulfilled
    date_requested = db.Column(db.DateTime, default=datetime.utcnow)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class InventoryItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit = db.Column(db.String(20), default='kg')
    expiration_date = db.Column(db.DateTime, nullable=False)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    date_matched = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='matched') # matched, completed
    donor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
