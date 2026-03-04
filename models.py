from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# 1. Users Table
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    password_hash = db.Column(db.String(255))
    role = db.Column(db.String(20))
    profile_image_url = db.Column(db.Text) 
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    strikes = db.Column(db.Integer, default=0)
    is_blocked = db.Column(db.Boolean, default=False)

# 2. Delivery Staff Table
class DeliveryStaff(db.Model):
    __tablename__ = 'delivery_staff'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer) 
    owner_id = db.Column(db.Integer) 
    staff_id_code = db.Column(db.String(20))
    aadhar_number = db.Column(db.String(20))
    status = db.Column(db.String(20), default='Free')
    # --- NEW: LIVE TRACKING ---
    current_lat = db.Column(db.String(50), nullable=True)
    current_lng = db.Column(db.String(50), nullable=True)
    is_present = db.Column(db.Boolean, default=True)

# 3. Stalls Table
class Stall(db.Model):
    __tablename__ = 'stalls'
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer) 
    stall_name = db.Column(db.String(150))
    fssai_number = db.Column(db.String(50))
    stall_image_url = db.Column(db.Text) 
    verification_status = db.Column(db.String(50))
    stall_prefix = db.Column(db.String(10))
    latitude = db.Column(db.String(50))
    longitude = db.Column(db.String(50))
    is_open = db.Column(db.Boolean, default=False)
    shop_open_time = db.Column(db.String(50), default="09:00 AM - 10:00 PM")
    delivery_time = db.Column(db.String(50), default="10:00 AM - 09:30 PM")
    breakfast_time = db.Column(db.String(50), default="08:00 AM - 11:30 AM")
    lunch_time = db.Column(db.String(50), default="12:00 PM - 03:30 PM")
    evening_time = db.Column(db.String(50), default="04:00 PM - 06:30 PM") # NEW: Evening Slot
    dinner_time = db.Column(db.String(50), default="07:00 PM - 10:00 PM")
    has_pending_refund = db.Column(db.Boolean, default=False)
    refund_amount_due = db.Column(db.Float, default=0.0)

# 4. Menu Items Table
class MenuItem(db.Model):
    __tablename__ = 'menu_items'
    id = db.Column(db.Integer, primary_key=True)
    stall_id = db.Column(db.Integer)
    name = db.Column(db.String(150))
    price = db.Column(db.Float)
    type = db.Column(db.String(150)) # UPDATED: Will store "Tiffin, Evening, Dinner"
    portion = db.Column(db.String(50)) 
    is_special = db.Column(db.Boolean, default=False)
    in_stock = db.Column(db.Boolean, default=True)
    image_url = db.Column(db.Text)

# 5. Orders Table (UPDATED)
class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer)
    stall_id = db.Column(db.Integer)
    delivery_staff_id = db.Column(db.Integer, nullable=True)
    
    # --- PHASE 1: NEW COLUMNS FOR VERIFICATION & PAYMENT ---
    verification_code = db.Column(db.String(10), nullable=True)
    payment_status = db.Column(db.String(20), default='Unpaid')
    payment_method = db.Column(db.String(20), default='Handcash')
    # -------------------------------------------------------
    is_settled = db.Column(db.Boolean, default=False)
    items_summary = db.Column(db.Text) 
    delivery_address = db.Column(db.String(255)) 
    delivery_lat = db.Column(db.String(50), nullable=True)
    delivery_lng = db.Column(db.String(50), nullable=True)
    order_type = db.Column(db.String(20)) 
    
    total_amount = db.Column(db.Float)
    status = db.Column(db.String(50), default='Pending') 
    special_request = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    cancellation_reason = db.Column(db.String(255), nullable=True)
    cancellation_time = db.Column(db.DateTime, nullable=True)

# 6. Reviews Table (NEW)
class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.Integer, primary_key=True)
    stall_id = db.Column(db.Integer)
    user_id = db.Column(db.Integer)
    user_name = db.Column(db.String(100))
    rating = db.Column(db.Float)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# 7. Favorites Table (NEW)
class Favorite(db.Model):
    __tablename__ = 'favorites'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    stall_id = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 8. Settlement History Table (NEW - For Permanent Ledger)
class SettlementHistory(db.Model):
    __tablename__ = 'settlement_history'
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer)
    staff_id = db.Column(db.Integer)
    total_cash_collected = db.Column(db.Float)
    expense_reason = db.Column(db.String(150), nullable=True)
    expense_amount = db.Column(db.Float, default=0.0)
    net_amount_handed_over = db.Column(db.Float)
    settled_at = db.Column(db.DateTime, default=datetime.utcnow)