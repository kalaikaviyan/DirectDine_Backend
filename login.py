from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash
from models import db, User, Stall, DeliveryStaff

login_bp = Blueprint('login', __name__)

@login_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    
    email_or_phone = data.get('email') or data.get('email_or_phone')
    password = data.get('password')

    user = User.query.filter((User.email == email_or_phone) | (User.phone == email_or_phone)).first()

    if user and check_password_hash(user.password_hash, password):
        
        stall_id = -1
        staff_id = -1
        is_open = False # NEW: Track if the stall is currently open
        
        if user.role == 'Owner':
            stall = Stall.query.filter_by(owner_id=user.id).first()
            if stall:
                stall_id = stall.id
                is_open = stall.is_open # Grab the true state from the DB!
                
        elif user.role == 'Delivery':
            staff = DeliveryStaff.query.filter_by(user_id=user.id).first()
            if staff:
                staff_id = staff.id

        return jsonify({
            "status": "success", 
            "message": "Login successful", 
            "userId": str(user.id),
            "name": user.full_name,
            "role": user.role,
            "stall_id": stall_id,
            "staff_id": staff_id,
            "is_open": is_open # Send it back to Android
        })
        
    return jsonify({"status": "error", "message": "Invalid credentials"}), 401