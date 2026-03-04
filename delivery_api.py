from flask import Blueprint, request, jsonify
from models import db, Order, DeliveryStaff, User, Stall
from datetime import datetime

delivery_bp = Blueprint('delivery_api', __name__)

@delivery_bp.route('/api/delivery/update_location', methods=['POST'])
def update_location():
    data = request.get_json()
    staff = DeliveryStaff.query.get(data.get('staff_id'))
    if staff:
        staff.current_lat = str(data.get('lat'))
        staff.current_lng = str(data.get('lng'))
        db.session.commit()
        return jsonify({"status": "success"})
    return jsonify({"status": "error"}), 404

@delivery_bp.route('/api/delivery/get_task', methods=['POST'])
def get_task():
    data = request.get_json()
    try:
        staff = DeliveryStaff.query.get(data.get('staff_id'))
        if not staff: return jsonify({"status": "error", "message": "Staff not found"})

        # --- PHASE 4: RETURN TO STALL OVERRIDE ---
        if staff.status == 'Returning':
            # Get the stall name of the LAST order to tell them where to go, and WHY (Delivered vs Canceled)
            order = Order.query.filter(Order.delivery_staff_id == staff.id, Order.status.in_(['Canceled', 'Delivered'])).order_by(Order.id.desc()).first()
            stall_name = "Stall"
            return_reason = "Canceled" # Default fallback
            if order:
                stall = Stall.query.get(order.stall_id)
                stall_name = stall.stall_name if stall else "Stall"
                return_reason = order.status # Will be 'Delivered' or 'Canceled'
            return jsonify({"status": "returning", "stall_name": stall_name, "return_reason": return_reason})

        order = Order.query.filter(Order.delivery_staff_id == data.get('staff_id'), Order.status.in_(['Preparing', 'Out_for_Delivery'])).first()
        if not order: return jsonify({"status": "empty"})
        
        customer = User.query.get(order.user_id)
        stall = Stall.query.get(order.stall_id)
        return jsonify({
            "status": "success", "order_id": order.id, "customer_name": customer.full_name if customer else "User",
            "customer_phone": customer.phone if customer else "", "delivery_address": order.delivery_address,
            "items_summary": order.items_summary, "total_amount": order.total_amount, "payment_status": order.payment_status,
            "order_status": order.status, "stall_name": stall.stall_name if stall else "Stall",
            "stall_lat": stall.latitude if stall else None, # ADDED
            "stall_lng": stall.longitude if stall else None # ADDED
        })
    except Exception as e: return jsonify({"status": "error", "message": str(e)}), 500

@delivery_bp.route('/api/delivery/check_pin', methods=['POST'])
def check_pin():
    data = request.get_json()
    try:
        order = Order.query.get(data.get('order_id'))
        if order and order.verification_code == data.get('code'):
            return jsonify({"status": "success", "payment_status": order.payment_status})
        return jsonify({"status": "error", "message": "Invalid PIN!"})
    except Exception as e: 
        return jsonify({"status": "error", "message": str(e)}), 500

@delivery_bp.route('/api/delivery/complete_delivery', methods=['POST'])
def complete_delivery():
    data = request.get_json()
    try:
        order = Order.query.get(data.get('order_id'))
        if order:
            order.status = 'Delivered'
            order.payment_status = 'Paid' 
            staff = DeliveryStaff.query.get(order.delivery_staff_id)
            if staff: staff.status = 'Returning' # CHANGED TO RETURNING
            db.session.commit()
            return jsonify({"status": "success", "message": "Order Delivered! Please return to stall."})
        return jsonify({"status": "error", "message": "Order not found!"})
    except Exception as e: 
        return jsonify({"status": "error", "message": str(e)}), 500

# --- NEW: ANTI-FRAUD USER UNREACHABLE LOGIC ---
@delivery_bp.route('/api/delivery/unreachable_cancel', methods=['POST'])
def unreachable_cancel():
    data = request.get_json()
    try:
        order = Order.query.get(data.get('order_id'))
        if not order: return jsonify({"status": "error", "message": "Order not found"}), 404

        user = User.query.get(order.user_id)
        if user:
            # Add a strike to the user for being unreachable
            user.strikes = (user.strikes or 0) + 1
            if user.strikes >= 5:
                user.is_blocked = True

        order.status = 'Canceled'
        order.cancellation_reason = 'User Unreachable'
        order.cancellation_time = datetime.utcnow()

        staff = DeliveryStaff.query.get(order.delivery_staff_id)
        if staff: 
            staff.status = 'Returning' # THEY MUST RETURN THE FOOD TO THE STALL!

        db.session.commit()
        return jsonify({"status": "success", "message": "Order canceled. User issued a fraud strike."})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

# --- NEW: CONFIRM RETURN TO STALL ---
@delivery_bp.route('/api/delivery/confirm_return', methods=['POST'])
def confirm_return():
    data = request.get_json()
    try:
        staff = DeliveryStaff.query.get(data.get('staff_id'))
        if staff:
            staff.status = 'Free' # Finally free to take new orders!
            db.session.commit()
            return jsonify({"status": "success", "message": "Returned successfully!"})
        return jsonify({"status": "error", "message": "Staff not found!"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500