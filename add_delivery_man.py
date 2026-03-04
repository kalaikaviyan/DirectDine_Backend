from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from models import db, User, DeliveryStaff, Stall 
from datetime import datetime
import base64 
import os     

add_staff_bp = Blueprint('add_delivery_man', __name__)

UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@add_staff_bp.route('/add_delivery_man', methods=['POST'])
def add_delivery_man():
    data = request.get_json()
    
    prefix = data.get('prefix')
    if prefix:
        prefix = prefix.upper() # Force strictly to UPPERCASE backend-side
        
    phone = data.get('phone')
    owner_id = data.get('owner_id')
    photo_base64 = data.get('photoBase64')
    
    if not photo_base64:
        return jsonify({"status": "error", "message": "Staff photo is compulsory"})

    # --- NEW: EARLY DUPLICATE PREFIX CHECK ---
    stall = Stall.query.filter_by(owner_id=owner_id).first()
    if stall:
        # If the stall doesn't have a prefix yet, the owner is trying to claim this new one.
        if not stall.stall_prefix:
            # Check if ANY other stall already took it
            existing_prefix_stall = Stall.query.filter_by(stall_prefix=prefix).first()
            if existing_prefix_stall:
                return jsonify({"status": "error", "message": f"The prefix '{prefix}' is already taken by another stall. Please choose a different one."})
        else:
            # If they already have a prefix, ensure we use their existing one, ignoring any junk data
            prefix = stall.stall_prefix
    else:
        return jsonify({"status": "error", "message": "Stall not found for this owner."})
    # -----------------------------------------

    # Generate AD3214 logic
    generated_id = f"{prefix}{phone[-4:]}"

    # HASH THE GENERATED ID TO USE AS THEIR PASSWORD
    hashed_password = generate_password_hash(generated_id)

    try:
        # 1. Create a User account for the delivery man
        new_user = User(
            full_name=data.get('name'),
            phone=phone,
            email=data.get('email'),
            password_hash=hashed_password, 
            role='Delivery',
            profile_image_url="", # Placeholder, will update after flush
            created_at=datetime.now()
        )
        db.session.add(new_user)
        db.session.flush() # Get new_user.id

        # --- Image Saving Logic ---
        filename = f"delivery_staff_{new_user.id}.jpg"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        clean_base64 = photo_base64
        if "," in clean_base64:
            clean_base64 = clean_base64.split(",")[1]
            
        with open(filepath, "wb") as fh:
            fh.write(base64.b64decode(clean_base64))
            
        new_user.profile_image_url = filepath
        # -------------------------------

        # 2. Add to delivery_staff table
        new_staff = DeliveryStaff(
            user_id=new_user.id,
            owner_id=owner_id,
            staff_id_code=generated_id,
            aadhar_number=data.get('aadhar'),
            status='Free'
        )
        db.session.add(new_staff)

        # 3. Update the Stall Prefix if this is the first time the owner is adding staff
        if not stall.stall_prefix:
            stall.stall_prefix = prefix

        db.session.commit()

        return jsonify({"status": "success", "generated_id": generated_id, "prefix_used": prefix})

    except Exception as e:
        db.session.rollback()
        import sys
        error_msg = str(e)
        print(f"DATABASE ERROR: {error_msg}", file=sys.stderr)
        
        # Catch duplicate emails or phone numbers
        if "Duplicate entry" in error_msg:
            return jsonify({"status": "error", "message": "Email or phone number already registered."})
            
        return jsonify({"status": "error", "message": f"Database Error: {error_msg}"})