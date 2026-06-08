from flask import Flask, render_template, request, redirect, url_for, flash, session
from models import db, User, InventoryItem, Donation, FoodRequest
from ml_model import predict_demand
import os
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = 'foodshareph_super_secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///foodshare.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def create_mock_data():
    if User.query.count() == 0:
        admin = User(username='admin', password='password', role='admin',
                     org_name="FoodShare System Admin", address="HQ", is_approved=True)
        donor = User(username='bakery', password='password', role='donor', 
                     org_name="Happy Bakes", address="123 Dasmarinas, Cavite", 
                     lat=14.3296, lng=120.9367, is_approved=True)
        charity = User(username='charity', password='password', role='recipient',
                       org_name="Cavite Food Bank", address="456 Imus, Cavite",
                       lat=14.4296, lng=120.9367, is_approved=True)
        db.session.add_all([admin, donor, charity])
        db.session.commit()

        item1 = InventoryItem(name="Sourdough Bread", quantity=50, unit="pcs", 
                              expiration_date=datetime.now() + timedelta(days=1), user_id=donor.id)
        db.session.add(item1)
        db.session.commit()
        
        req1 = FoodRequest(description="Hot meals for 50 people", quantity_needed=50, recipient_id=charity.id)
        db.session.add(req1)
        db.session.commit()

with app.app_context():
    db.create_all()
    create_mock_data()

@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') == 'admin': return redirect(url_for('admin_dashboard'))
        elif session.get('role') == 'donor': return redirect(url_for('inventory'))
        else: return redirect(url_for('recipient_dashboard'))
    return render_template('index.html')

@app.route('/login_page')
def login_page():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    user = User.query.filter_by(username=username, password=password).first()
    
    if user:
        if not user.is_approved and user.role != 'admin':
            flash('Your account is pending admin approval.', 'warning')
            return redirect(url_for('login_page'))
            
        session['user_id'] = user.id
        session['role'] = user.role
        session['org_name'] = user.org_name
        flash('Logged in successfully.', 'success')
        
        if user.role == 'admin': return redirect(url_for('admin_dashboard'))
        elif user.role == 'donor': return redirect(url_for('inventory'))
        else: return redirect(url_for('recipient_dashboard'))
        
    flash('Invalid credentials.', 'danger')
    return redirect(url_for('login_page'))

@app.route('/apply', methods=['POST'])
def apply():
    username = request.form.get('username')
    password = request.form.get('password')
    org_name = request.form.get('org_name')
    role = request.form.get('role')
    address = request.form.get('address')
    
    if User.query.filter_by(username=username).first():
        flash('Username already exists. Please choose a different one.', 'danger')
        return redirect(url_for('login_page'))
        
    new_user = User(
        username=username, 
        password=password, 
        role=role, 
        org_name=org_name, 
        address=address, 
        is_approved=False
    )
    db.session.add(new_user)
    db.session.commit()
    
    flash('Your application has been submitted and is pending admin approval!', 'success')
    return redirect(url_for('login_page'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# --- ADMIN ROUTES ---
@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('role') != 'admin': return redirect(url_for('index'))
    
    users = User.query.filter(User.role != 'admin').all()
    total_food_saved = db.session.query(db.func.sum(Donation.quantity)).scalar() or 0
    pending_users = User.query.filter_by(is_approved=False).count()
    active_users = User.query.filter_by(is_approved=True, role='donor').count() + User.query.filter_by(is_approved=True, role='recipient').count()
    requests = FoodRequest.query.all()
    
    return render_template('admin_dashboard.html', 
                           users=users, 
                           total_food=total_food_saved,
                           pending_count=pending_users,
                           active_count=active_users,
                           food_requests=requests)

@app.route('/admin/register_center', methods=['POST'])
def register_center():
    if session.get('role') != 'admin': return redirect(url_for('index'))
    
    username = request.form.get('username')
    password = request.form.get('password')
    org_name = request.form.get('org_name')
    role = request.form.get('role')
    address = request.form.get('address')
    
    if User.query.filter_by(username=username).first():
        flash('Username already exists.', 'danger')
    else:
        new_user = User(username=username, password=password, role=role, org_name=org_name, address=address, is_approved=True)
        db.session.add(new_user)
        db.session.commit()
        flash(f'{org_name} successfully registered!', 'success')
        
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/approve/<int:user_id>')
def approve_user(user_id):
    if session.get('role') != 'admin': return redirect(url_for('index'))
    user = User.query.get(user_id)
    if user:
        user.is_approved = True
        db.session.commit()
        flash(f'User {user.username} approved.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete/<int:user_id>')
def delete_user(user_id):
    if session.get('role') != 'admin': return redirect(url_for('index'))
    user = User.query.get(user_id)
    if user:
        db.session.delete(user)
        db.session.commit()
        flash('User deleted successfully.', 'info')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/broadcast/<int:req_id>')
def broadcast_request(req_id):
    if session.get('role') != 'admin': return redirect(url_for('index'))
    req = FoodRequest.query.get(req_id)
    if req and req.status == 'pending_admin':
        req.status = 'pending_donor'
        db.session.commit()
        flash('Request successfully broadcasted to all Donors!', 'success')
    return redirect(url_for('admin_dashboard'))

# --- RECIPIENT ROUTES ---
@app.route('/recipient/dashboard')
def recipient_dashboard():
    if session.get('role') != 'recipient': return redirect(url_for('index'))
    
    my_requests = FoodRequest.query.filter_by(recipient_id=session['user_id']).order_by(FoodRequest.date_requested.desc()).all()
    donors = User.query.filter_by(role='donor', is_approved=True).all()
    donations_received = Donation.query.filter_by(recipient_id=session['user_id']).all()
    total_meals_received = sum([d.quantity for d in donations_received])
    
    return render_template('recipient_dashboard.html', requests=my_requests, donors=donors, history=donations_received, total_received=total_meals_received)

@app.route('/recipient/request_food', methods=['POST'])
def request_food():
    if session.get('role') != 'recipient': return redirect(url_for('index'))
    desc = request.form.get('description')
    qty = request.form.get('quantity')
    
    req = FoodRequest(description=desc, quantity_needed=qty, recipient_id=session['user_id'])
    db.session.add(req)
    db.session.commit()
    flash('Food request submitted to Admin!', 'success')
    return redirect(url_for('recipient_dashboard'))

# --- DONOR ROUTES ---
@app.route('/inventory', methods=['GET', 'POST'])
def inventory():
    if session.get('role') != 'donor': return redirect(url_for('index'))
    user = User.query.get(session['user_id'])
    
    if request.method == 'POST':
        name = request.form.get('name')
        unit = request.form.get('unit')
        try:
            quantity = int(request.form.get('quantity'))
            days = int(request.form.get('days_to_expire'))
            if quantity <= 0 or days <= 0:
                raise ValueError
        except (ValueError, TypeError):
            flash('Invalid quantity or days. Must be a positive number.', 'danger')
            return redirect(url_for('inventory'))
        
        new_item = InventoryItem(
            name=name, quantity=quantity, unit=unit,
            expiration_date=datetime.now() + timedelta(days=days),
            user_id=user.id
        )
        db.session.add(new_item)
        db.session.commit()
        flash('Item added to inventory.', 'success')
        return redirect(url_for('inventory'))
        
    items = InventoryItem.query.filter_by(user_id=user.id).all()
    now = datetime.now()
    for item in items:
        item.is_expiring = (item.expiration_date - now).days <= 1
        
    active_requests = FoodRequest.query.filter_by(status='pending_donor').all()
    tomorrow_demand = predict_demand(5, 0, 0.9)
    total_saved = db.session.query(db.func.sum(Donation.quantity)).filter_by(donor_id=user.id).scalar() or 0
        
    return render_template('inventory.html', items=items, requests=active_requests, ai_demand=tomorrow_demand, org_name=session['org_name'], total_saved=total_saved)

@app.route('/donor/fulfill_request/<int:req_id>', methods=['GET', 'POST'])
def fulfill_request(req_id):
    if session.get('role') != 'donor': return redirect(url_for('index'))
    
    req = FoodRequest.query.get(req_id)
    if not req or req.status != 'pending_donor':
        flash('Request no longer available.', 'warning')
        return redirect(url_for('inventory'))
        
    if request.method == 'GET':
        items = InventoryItem.query.filter_by(user_id=session['user_id']).all()
        return render_template('fulfill_request.html', req=req, items=items)

    item_id = request.form.get('item_id')
    try:
        quantity = int(request.form.get('quantity'))
        if quantity <= 0: raise ValueError
    except (ValueError, TypeError):
        flash('Invalid quantity. Must be a positive number.', 'danger')
        return redirect(url_for('inventory'))
    
    item = InventoryItem.query.filter_by(id=item_id, user_id=session['user_id']).first()
    if item and item.quantity >= quantity:
        item.quantity -= quantity
        if item.quantity == 0:
            db.session.delete(item)
            
        req.quantity_needed -= quantity
        if req.quantity_needed <= 0:
            req.status = 'fulfilled'
            
        donation = Donation(
            item_name=item.name,
            quantity=quantity,
            status='completed',
            donor_id=session['user_id'],
            recipient_id=req.recipient_id
        )
        db.session.add(donation)
        db.session.commit()
        flash(f'You have successfully pledged to fulfill the request for {req.requester.org_name}!', 'success')
    else:
        flash('Invalid quantity or item.', 'danger')
        
    return redirect(url_for('inventory'))

@app.route('/donations')
def donations():
    if 'user_id' not in session: 
        return redirect(url_for('login_page'))
    
    inventory = []
    if session.get('role') == 'donor':
        inventory = InventoryItem.query.filter_by(user_id=session['user_id']).all()
        
    # Fetch all approved recipient organizations to display on the map
    recipients = User.query.filter_by(role='recipient', is_approved=True).all()
    charities = [
        {
            'id': r.id,
            'name': r.org_name,
            'address': r.address,
            'lat': r.lat if r.lat else 14.3296,
            'lng': r.lng if r.lng else 120.9367
        } for r in recipients
    ]
    
    return render_template('donations.html', charities=charities, inventory=inventory)

@app.route('/donor/donate', methods=['POST'])
def make_donation():
    if session.get('role') != 'donor': return redirect(url_for('index'))
    
    recipient_id = request.form.get('recipient_id')
    item_id = request.form.get('item_id')
    try:
        quantity = int(request.form.get('quantity'))
        if quantity <= 0: raise ValueError
    except (ValueError, TypeError):
        flash('Invalid quantity. Must be a positive number.', 'danger')
        return redirect(url_for('donations'))
    
    item = InventoryItem.query.filter_by(id=item_id, user_id=session['user_id']).first()
    if item and item.quantity >= quantity:
        item.quantity -= quantity
        if item.quantity == 0:
            db.session.delete(item)
            
        donation = Donation(
            item_name=item.name,
            quantity=quantity,
            status='completed',
            donor_id=session['user_id'],
            recipient_id=recipient_id
        )
        db.session.add(donation)
        db.session.commit()
        flash('Donation matched! The recipient has been notified.', 'success')
    else:
        flash('Invalid quantity or item.', 'danger')
        
    return redirect(url_for('donations'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
