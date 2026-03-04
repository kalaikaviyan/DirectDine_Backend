from flask import Blueprint, request, jsonify
from models import db, Order, Stall, DeliveryStaff, User
import sys
import traceback

fetch_user_orders_bp = Blueprint('fetch_user_orders', __name__)

@fetch_user_orders_bp.route('/api/user/get_my_orders', methods=['POST'])
def get_my_orders():
    data = request.get_json()
    user_id = data.get('user_id')

    if not user_id:
        return jsonify({"status": "error", "message": "User ID required"}), 400

    try:
        # Safe fetch all orders for this user
        orders = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()

        order_list = []
        for order in orders:
            try:
                # 1. Get Stall Name safely
                stall = Stall.query.get(order.stall_id)
                stall_name = stall.stall_name if stall else "Unknown Stall"

                # 2. Get Delivery Man Details safely
                delivery_man_name = None
                delivery_man_phone = None
                delivery_man_photo = None

                if order.delivery_staff_id:
                    staff = DeliveryStaff.query.get(order.delivery_staff_id)
                    if staff:
                        staff_user = User.query.get(staff.user_id)
                        if staff_user:
                            delivery_man_name = staff_user.full_name
                            delivery_man_phone = staff_user.phone
                            # Fix the image path for Android (replace backslashes)
                            raw_photo = staff_user.profile_image_url
                            if raw_photo:
                                delivery_man_photo = raw_photo.replace("\\", "/")

                # Format date safely
                date_str = ""
                if order.created_at:
                    # CHANGED: Formatted as YYYY-MM-DD so Android's filter perfectly matches it!
                    date_str = order.created_at.strftime("%Y-%m-%d | %I:%M %p")

                order_list.append({
                    "order_id": order.id,
                    "stall_name": stall_name,
                    "items_summary": order.items_summary,
                    "total_amount": float(order.total_amount) if order.total_amount else 0.0,
                    "status": order.status,
                    "created_at": date_str,
                    "verification_code": order.verification_code,
                    "delivery_man_name": delivery_man_name,
                    "delivery_man_phone": delivery_man_phone,
                    "delivery_man_photo": delivery_man_photo,
                    "payment_method": order.payment_method
                })
            except Exception as inner_e:
                print(f"Error parsing order ID {order.id}: {str(inner_e)}", file=sys.stderr)
                continue # Skip the broken order and keep loading the rest!

        return jsonify({"status": "success", "orders": order_list})

    except Exception as e:
        # Print the exact crash line to your Flask console!
        traceback.print_exc()
        return jsonify({"status": "error", "message": str(e)}), 500