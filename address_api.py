from flask import Blueprint, request, jsonify
from models import db
# Using direct SQL execution for the new table since we didn't add a SQLAlchemy class for it yet
from sqlalchemy import text 

address_bp = Blueprint('address_api', __name__)

@address_bp.route('/api/user/get_addresses', methods=['POST'])
def get_addresses():
    data = request.get_json()
    user_id = data.get('user_id')
    try:
        sql = text("SELECT id, title, address_text, latitude, longitude, is_default FROM user_addresses WHERE user_id = :uid ORDER BY is_default DESC, id DESC")
        result = db.session.execute(sql, {"uid": user_id}).fetchall()
        
        addresses = []
        for row in result:
            addresses.append({
                "id": row[0],
                "title": row[1],
                "address_text": row[2],
                "latitude": row[3],
                "longitude": row[4],
                "is_default": bool(row[5])
            })
        return jsonify({"status": "success", "addresses": addresses})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@address_bp.route('/api/user/add_address', methods=['POST'])
def add_address():
    data = request.get_json()
    try:
        # If this is their first address, make it default automatically
        check_sql = text("SELECT count(*) FROM user_addresses WHERE user_id = :uid")
        count = db.session.execute(check_sql, {"uid": data.get('user_id')}).scalar()
        is_def = True if count == 0 else False

        insert_sql = text("""
            INSERT INTO user_addresses (user_id, title, address_text, latitude, longitude, is_default) 
            VALUES (:uid, :title, :addr, :lat, :lng, :is_def)
        """)
        db.session.execute(insert_sql, {
            "uid": data.get('user_id'), "title": data.get('title'), "addr": data.get('address_text'),
            "lat": data.get('latitude'), "lng": data.get('longitude'), "is_def": is_def
        })
        db.session.commit()
        return jsonify({"status": "success", "message": "Address saved!"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

@address_bp.route('/api/user/set_default_address', methods=['POST'])
def set_default_address():
    data = request.get_json()
    user_id = data.get('user_id')
    address_id = data.get('address_id')
    try:
        # Remove default from all
        db.session.execute(text("UPDATE user_addresses SET is_default = FALSE WHERE user_id = :uid"), {"uid": user_id})
        # Set new default
        db.session.execute(text("UPDATE user_addresses SET is_default = TRUE WHERE id = :aid AND user_id = :uid"), {"aid": address_id, "uid": user_id})
        db.session.commit()
        return jsonify({"status": "success"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

@address_bp.route('/api/user/delete_address', methods=['POST'])
def delete_address():
    data = request.get_json()
    try:
        db.session.execute(text("DELETE FROM user_addresses WHERE id = :aid"), {"aid": data.get('address_id')})
        db.session.commit()
        return jsonify({"status": "success"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500