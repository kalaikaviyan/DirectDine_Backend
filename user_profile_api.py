from flask import Blueprint, request, jsonify
from models import db, User
from werkzeug.security import generate_password_hash, check_password_hash
import re
import os
import base64
import uuid

user_profile_bp = Blueprint('user_profile_api', __name__)

# Ensure uploads folder exists
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@user_profile_bp.route('/api/user/get_profile', methods=['POST'])
def get_profile():
    data = request.get_json()
    user_id = data.get('user_id')
    try:
        user = User.query.get(user_id)
        if user:
            return jsonify({
                "status": "success",
                "full_name": user.full_name,
                "phone": user.phone,
                "email": user.email,
                "profile_image_url": user.profile_image_url
            })
        return jsonify({"status": "error", "message": "User not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@user_profile_bp.route('/api/user/update_profile', methods=['POST'])
def update_profile():
    data = request.get_json()
    try:
        user = User.query.get(data.get('user_id'))
        if not user:
            return jsonify({"status": "error", "message": "User not found"}), 404

        user.full_name = data.get('full_name')
        user.phone = data.get('phone')
        user.email = data.get('email')
        
        # --- THE FIX: BASE64 IMAGE DECODING & SAVING ---
        image_base64 = data.get('profile_image_base64')
        if image_base64:
            try:
                # Generate a unique filename using their ID
                filename = f"user_profile_{user.id}_{uuid.uuid4().hex[:6]}.jpg"
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                
                # Decode the base64 string
                image_data = base64.b64decode(image_base64)
                
                # Write the binary data to the actual uploads folder
                with open(filepath, "wb") as fh:
                    fh.write(image_data)
                
                # Update the database column to point to the new file
                user.profile_image_url = filename
            except Exception as img_err:
                print(f"Error saving image: {img_err}")
                # We won't crash the whole update if the image fails, just print the error

        db.session.commit()
        return jsonify({"status": "success", "message": "Profile updated successfully!"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

@user_profile_bp.route('/api/user/verify_current_password', methods=['POST'])
def verify_current_password():
    data = request.get_json()
    user_id = data.get('user_id')
    current_pass = data.get('current_password')

    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({"status": "error", "message": "User not found"}), 404

        if check_password_hash(user.password_hash, current_pass):
            return jsonify({"status": "success", "message": "Password verified"})
        else:
            return jsonify({"status": "error", "message": "Incorrect current password"}), 401

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@user_profile_bp.route('/api/user/change_password', methods=['POST'])
def change_password():
    data = request.get_json()
    user_id = data.get('user_id')
    current_pass = data.get('current_password')
    new_pass = data.get('new_password')

    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({"status": "error", "message": "User not found"}), 404

        if not check_password_hash(user.password_hash, current_pass):
            return jsonify({"status": "error", "message": "Incorrect current password"}), 401

        if len(new_pass) < 6 or len(new_pass) > 8:
            return jsonify({"status": "error", "message": "Password must be 6-8 characters"}), 400
        if not re.search(r"[A-Z]", new_pass):
            return jsonify({"status": "error", "message": "Requires at least 1 uppercase letter"}), 400
        if not re.search(r"\d", new_pass):
            return jsonify({"status": "error", "message": "Requires at least 1 number"}), 400
        if not re.search(r"[@$!%*?&]", new_pass):
            return jsonify({"status": "error", "message": "Requires at least 1 special character"}), 400

        user.password_hash = generate_password_hash(new_pass)
        db.session.commit()
        return jsonify({"status": "success", "message": "Password changed successfully!"})

    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500