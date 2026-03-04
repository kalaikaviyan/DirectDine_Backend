from flask import Blueprint, request, jsonify
from models import db, Order, DeliveryStaff, Stall, User

tracking_bp = Blueprint('tracking_api', __name__)

@tracking_bp.route('/api/get_tracking_data', methods=['POST'])
def get_tracking_data():
    data = request.get_json()
    try:
        order = Order.query.get(data.get('order_id'))
        if not order: return jsonify({"status": "error"})

        driver_lat, driver_lng = None, None
        if order.delivery_staff_id:
            staff = DeliveryStaff.query.get(order.delivery_staff_id)
            if staff: driver_lat, driver_lng = staff.current_lat, staff.current_lng

        stall = Stall.query.get(order.stall_id)
        return jsonify({
            "status": "success", "status_text": order.status,
            "driver_lat": driver_lat, "driver_lng": driver_lng,
            "user_lat": order.delivery_lat, "user_lng": order.delivery_lng,
            "stall_lat": stall.latitude if stall else None, "stall_lng": stall.longitude if stall else None
        })
    except Exception as e: return jsonify({"status": "error"}), 500

@tracking_bp.route('/api/delivery/get_profile', methods=['POST'])
def get_delivery_profile():
    data = request.get_json()
    staff_id = data.get('staff_id')
    
    try:
        staff = DeliveryStaff.query.get(staff_id)
        if not staff:
            return jsonify({"status": "error", "message": "Staff record not found"}), 404
            
        user = User.query.get(staff.user_id)
        if not user:
            return jsonify({"status": "error", "message": "User login not found"}), 404

        # Mask Aadhar for security (e.g. XXXX XXXX 1234)
        aadhar = staff.aadhar_number or ""
        masked_aadhar = f"XXXX XXXX {aadhar[-4:]}" if len(aadhar) >= 4 else aadhar

        return jsonify({
            "status": "success",
            "full_name": user.full_name,
            "staff_id_code": staff.staff_id_code,
            "phone": user.phone,
            "aadhar_number": masked_aadhar,
            "profile_image_url": user.profile_image_url
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500