from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from models import db, User, Stall
from datetime import datetime 
import base64 # <--- NEW: Import base64 for decoding
import os     # <--- NEW: Import os for file handling

register_stall_bp = Blueprint('register_stall', __name__)

# NEW: Create the uploads directory if it doesn't exist
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@register_stall_bp.route('/register_stall', methods=['POST'])
def register_stall():
    data = request.get_json()
    
    # NEW: Strict check for Stall Photo
    stall_photo = data.get('stallImageBase64')
    if not stall_photo:
        return jsonify({"status": "error", "message": "Stall photo is compulsory"})

    # 1. Check if email already exists
    existing_user = User.query.filter_by(email=data.get('email')).first()
    if existing_user:
        return jsonify({"status": "error", "message": "Email already registered"})

    # Securely hash the password
    raw_password = data.get('passwordHash')
    hashed_password = generate_password_hash(raw_password)

   # 2. First, create the Owner account
    new_owner = User(
        full_name=data.get('fullName'), 
        phone=data.get('phone'),
        email=data.get('email'),
        password_hash=hashed_password, 
        role='Owner', # Hardcode this to be safe
        profile_image_url="", 
        created_at=datetime.now()
    )
    
    try:
        db.session.add(new_owner)
        db.session.flush() # This triggers MySQL to generate the new ID for this owner
        
        # --- NEW: Image Saving Logic ---
        # Create a unique file name and path
        filename = f"stall_owner_{new_owner.id}.jpg"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        # Clean the string if Android added a header (e.g., "data:image/jpeg;base64,")
        clean_base64 = stall_photo
        if "," in clean_base64:
            clean_base64 = clean_base64.split(",")[1]
            
        # Decode and save the physical file to your computer
        with open(filepath, "wb") as fh:
            fh.write(base64.b64decode(clean_base64))
        # -------------------------------
        
        # 3. Use new_owner.id (The real ID from MySQL) for the Stall
        new_stall = Stall(
            owner_id=new_owner.id, # <--- DO NOT USE data.get('owner_id')
            stall_name=data.get('stallName'),
            fssai_number=data.get('fssaiNumber'),
            stall_image_url=filepath, # <--- CHANGED: Saving the short file path instead of the massive string
            verification_status='Verified 1', # Since you validate 14 digits in Android
            latitude=data.get('latitude'),    # <--- NEW: Saving latitude
            longitude=data.get('longitude')   # <--- NEW: Saving longitude
        )
        
        db.session.add(new_stall)
        db.session.commit()
        return jsonify({"status": "success", "message": "Registered successfully!"})

    except Exception as e:
        db.session.rollback()
        import sys
        error_msg = str(e)
        print(f"DATABASE ERROR: {error_msg}", file=sys.stderr)
        
        # Check if it's a duplicate entry error
        if "Duplicate entry" in error_msg:
            return jsonify({"status": "error", "message": "This email or phone is already registered."})
            
        return jsonify({"status": "error", "message": "Database Error: " + error_msg})