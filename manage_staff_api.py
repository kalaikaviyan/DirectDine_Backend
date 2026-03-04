from flask import Blueprint, request, jsonify
from models import db, DeliveryStaff, User
import base64
import os
import time

manage_staff_bp = Blueprint('manage_staff_api', __name__)

@manage_staff_bp.route('/api/owner/edit_staff', methods=['POST'])
def edit_staff():
    data = request.get_json()
    staff_id = data.get('staff_id')
    new_name = data.get('name')         # Fetch the new name
    new_phone = data.get('phone')
    new_email = data.get('email')
    photo_base64 = data.get('photoBase64') # Fetch the new base64 image string
    
    try:
        staff = DeliveryStaff.query.get(staff_id)
        if not staff: 
            return jsonify({"status": "error", "message": "Staff not found"}), 404
        
        user = User.query.get(staff.user_id)
        if user:
            # 1. Update text details (Name, Phone, Email)
            if new_name:
                user.full_name = new_name
            if new_phone:
                user.phone = new_phone
            if new_email:
                user.email = new_email
                
            # 2. Process and save the new photo to the "uploads" folder
            if photo_base64:
                try:
                    # Remove the "data:image/jpeg;base64," prefix if it exists
                    if "," in photo_base64:
                        photo_base64 = photo_base64.split(",")[1]
                    
                    # Decode the Base64 string into raw image bytes
                    img_data = base64.b64decode(photo_base64)
                    
                    # Generate a unique filename exactly like your other files (e.g., delivery_staff_56_1700000.jpg)
                    filename = f"delivery_staff_{staff.id}_{int(time.time())}.jpg"
                    
                    # Ensure the uploads directory exists (it should, based on your screenshot)
                    upload_dir = 'uploads'
                    os.makedirs(upload_dir, exist_ok=True)
                    
                    filepath = os.path.join(upload_dir, filename)
                    
                    # Save the image to your computer's hard drive inside the uploads folder
                    with open(filepath, 'wb') as f:
                        f.write(img_data)
                        
                    # Save the new filename to the database
                    user.profile_image_url = filename
                except Exception as img_e:
                    print(f"Error decoding or saving image: {img_e}")
                    # We continue saving the text details even if the image conversion fails

            db.session.commit()
            return jsonify({"status": "success", "message": "Staff details updated!"})
            
        return jsonify({"status": "error", "message": "User login not found"}), 404
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

@manage_staff_bp.route('/api/owner/delete_staff', methods=['POST'])
def delete_staff():
    data = request.get_json()
    staff_id = data.get('staff_id')
    
    try:
        staff = DeliveryStaff.query.get(staff_id)
        if not staff: 
            return jsonify({"status": "error", "message": "Staff not found"}), 404
        
        user = User.query.get(staff.user_id)
        
        # 1. Delete their login access
        if user:
            db.session.delete(user) 
            
        # 2. Delete their staff profile
        db.session.delete(staff)
        
        db.session.commit()
        return jsonify({"status": "success", "message": "Staff permanently deleted & access revoked."})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
@manage_staff_bp.route('/api/owner/toggle_attendance', methods=['POST'])
def toggle_attendance():
    data = request.get_json()
    staff_id = data.get('staff_id')
    is_present = data.get('is_present')
    
    try:
        staff = DeliveryStaff.query.get(staff_id)
        if not staff: 
            return jsonify({"status": "error", "message": "Staff not found"}), 404
            
        staff.is_present = is_present
        db.session.commit()
        return jsonify({"status": "success", "message": "Attendance updated!"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500