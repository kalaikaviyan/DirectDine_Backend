from flask import Blueprint, jsonify
from models import db, Stall, User, Review
from sqlalchemy.sql import func

fetch_stalls_bp = Blueprint('fetch_stalls', __name__)

@fetch_stalls_bp.route('/api/user/stalls', methods=['GET'])
def get_active_stalls():
    try:
        stalls = Stall.query.all()
        
        stall_list = []
        for stall in stalls:
            owner = User.query.get(stall.owner_id)
            phone_to_call = owner.phone if owner else ""

            # CALCULATE REAL AVERAGE RATING
            avg_rating = db.session.query(func.avg(Review.rating)).filter(Review.stall_id == stall.id).scalar()
            display_rating = str(round(avg_rating, 1)) if avg_rating else "New"

            stall_list.append({
                "stall_id": stall.id,
                "stall_name": stall.stall_name,
                "tags": "Campus Food • Quick Bites", 
                "rating": display_rating, 
                "is_open": stall.is_open,
                "latitude": stall.latitude,
                "longitude": stall.longitude,
                "contact_phone": phone_to_call
            })

        return jsonify({
            "status": "success",
            "stalls": stall_list
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500