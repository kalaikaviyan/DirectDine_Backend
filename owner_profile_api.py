from flask import Blueprint, request, jsonify
from models import db, User, Stall
import os
import base64
import uuid

owner_profile_bp = Blueprint('owner_profile_api', __name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@owner_profile_bp.route('/api/owner/get_profile', methods=['POST'])
def get_owner_profile():
    data = request.get_json()
    owner_id = data.get('owner_id')
    
    try:
        user = User.query.get(owner_id)
        if not user:
            return jsonify({"status": "error", "message": "Owner not found"}), 404
            
        stall = Stall.query.filter_by(owner_id=owner_id).first()
        if not stall:
            return jsonify({"status": "error", "message": "Stall not found"}), 404

        return jsonify({
            "status": "success",
            "full_name": user.full_name,
            "phone": user.phone,
            "email": user.email,
            "owner_image_url": user.profile_image_url,
            "stall_name": stall.stall_name,
            "stall_prefix": stall.stall_prefix,
            "fssai": stall.fssai_number,
            "location": f"Lat: {stall.latitude}, Lng: {stall.longitude}", # Or format however you prefer
            "stall_image_url": stall.stall_image_url
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@owner_profile_bp.route('/api/owner/update_profile', methods=['POST'])
def update_owner_profile():
    data = request.get_json()
    owner_id = data.get('owner_id')
    
    try:
        user = User.query.get(owner_id)
        stall = Stall.query.filter_by(owner_id=owner_id).first()
        
        if not user or not stall:
            return jsonify({"status": "error", "message": "Record not found"}), 404

        # Only the name is editable as per your requirement
        user.full_name = data.get('full_name')

        # Handle Owner Image Upload
        owner_b64 = data.get('owner_image_base64')
        if owner_b64:
            try:
                filename = f"owner_{user.id}_{uuid.uuid4().hex[:6]}.jpg"
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                with open(filepath, "wb") as fh:
                    fh.write(base64.b64decode(owner_b64))
                user.profile_image_url = filename
            except Exception as e: print(e)

        # Handle Stall Image Upload
        stall_b64 = data.get('stall_image_base64')
        if stall_b64:
            try:
                filename = f"stall_{stall.id}_{uuid.uuid4().hex[:6]}.jpg"
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                with open(filepath, "wb") as fh:
                    fh.write(base64.b64decode(stall_b64))
                stall.stall_image_url = filename
            except Exception as e: print(e)

        db.session.commit()
        return jsonify({"status": "success", "message": "Profile updated successfully!"})

    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500