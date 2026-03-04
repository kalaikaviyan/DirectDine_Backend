from flask import Blueprint, request, jsonify
from models import db, Stall

store_timings_bp = Blueprint('store_timings', __name__)

@store_timings_bp.route('/api/owner/get_timings', methods=['POST'])
def get_timings():
    data = request.get_json()
    stall = Stall.query.get(data.get('stall_id'))
    if stall:
        return jsonify({
            "status": "success",
            "shop_open_time": stall.shop_open_time,
            "delivery_time": stall.delivery_time,
            "breakfast_time": stall.breakfast_time,
            "lunch_time": stall.lunch_time,
            "evening_time": stall.evening_time, # NEW
            "dinner_time": stall.dinner_time
        })
    return jsonify({"status": "error", "message": "Stall not found"})

@store_timings_bp.route('/api/owner/update_timings', methods=['POST'])
def update_timings():
    data = request.get_json()
    stall = Stall.query.get(data.get('stall_id'))
    
    if not stall:
        return jsonify({"status": "error", "message": "Stall not found"}), 404

    stall.shop_open_time = data.get('shop_open_time', stall.shop_open_time)
    stall.delivery_time = data.get('delivery_time', stall.delivery_time)
    stall.breakfast_time = data.get('breakfast_time', stall.breakfast_time)
    stall.lunch_time = data.get('lunch_time', stall.lunch_time)
    stall.evening_time = data.get('evening_time', stall.evening_time) # NEW
    stall.dinner_time = data.get('dinner_time', stall.dinner_time)

    try:
        db.session.commit()
        return jsonify({"status": "success", "message": "Timings updated successfully!"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500