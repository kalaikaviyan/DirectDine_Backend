from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from models import db, User
from datetime import datetime

signup_bp = Blueprint('signup', __name__)

@signup_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    
    # Check if user already exists
    existing_user = User.query.filter_by(email=data.get('email')).first()
    if existing_user:
        return jsonify({"status": "error", "message": "Email already registered"})

    # Securely hash the password before saving
    raw_password = data.get('passwordHash')
    hashed_password = generate_password_hash(raw_password)

    # Create new user
    new_user = User(
        full_name=data.get('fullName'), 
        phone=data.get('phone'),
        email=data.get('email'),
        password_hash=hashed_password, # <--- Now saving the scrambled hash
        role=data.get('role', 'User'),
        profile_image_url="", # <--- FIXED: Satisfies database requirement for non-owner
        created_at=datetime.utcnow()
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({"status": "success", "message": "Account created successfully!"})