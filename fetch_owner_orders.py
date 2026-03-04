from flask import Blueprint, request, jsonify
from models import db, Order, User, DeliveryStaff, Stall

fetch_owner_orders_bp = Blueprint('fetch_owner_orders', __name__)

@fetch_owner_orders_bp.route('/api/owner/get_live_orders', methods=['POST'])
def get_live_orders():
    data = request.get_json()
    stall_id = data.get('stall_id')

    if not stall_id:
        return jsonify({"status": "error", "message": "Stall ID required"}), 400

    try:
        orders = Order.query.filter(
            Order.stall_id == stall_id,
            Order.status.in_(['Pending', 'Preparing'])
        ).order_by(Order.created_at.desc()).all()

        order_list = []
        for order in orders:
            customer = User.query.get(order.user_id)
            
            # Get Delivery Man details if assigned!
            staff_name = "Not Assigned"
            staff_phone = ""
            if order.delivery_staff_id:
                staff = DeliveryStaff.query.get(order.delivery_staff_id)
                if staff:
                    staff_user = User.query.get(staff.user_id)
                    staff_name = staff_user.full_name if staff_user else "Unknown"
                    staff_phone = staff_user.phone if staff_user else ""

            order_list.append({
                "order_id": order.id,
                "customer_name": customer.full_name if customer else "Unknown",
                "customer_phone": customer.phone if customer else "",
                "items_summary": order.items_summary,
                "total_amount": order.total_amount,
                "delivery_address": order.delivery_address,
                "special_request": order.special_request,
                "order_type": order.order_type,
                "status": order.status,
                "payment_status": order.payment_status,
                "payment_method": order.payment_method,
                "verification_code": order.verification_code,
                "staff_name": staff_name, # NEW
                "staff_phone": staff_phone # NEW
            })


        stall = Stall.query.get(stall_id)
        is_locked = stall.has_pending_refund if stall else False
        refund_amount = stall.refund_amount_due if stall else 0.0

        return jsonify({
            "status": "success", 
            "orders": order_list,
            "is_account_locked": is_locked,
            "refund_owed": refund_amount
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
@fetch_owner_orders_bp.route('/api/owner/get_history_orders', methods=['POST'])
def get_history_orders():
    data = request.get_json()
    stall_id = data.get('stall_id')
    filter_date = data.get('filter_date') # Expected format: "YYYY-MM-DD"

    if not stall_id:
        return jsonify({"status": "error", "message": "Stall ID required"}), 400

    try:
        query = Order.query.filter(
            Order.stall_id == stall_id,
            Order.status.in_(['Out_for_Delivery', 'Delivered', 'Canceled'])
        )

        # Apply Date Filter if provided
        if filter_date:
            query = query.filter(db.func.date(Order.created_at) == filter_date)

        orders = query.order_by(Order.created_at.desc()).all()

        order_list = []
        for order in orders:
            customer = User.query.get(order.user_id)
            
            staff_name = "Not Assigned"
            if order.delivery_staff_id:
                staff = DeliveryStaff.query.get(order.delivery_staff_id)
                if staff:
                    staff_user = User.query.get(staff.user_id)
                    staff_name = staff_user.full_name if staff_user else "Unknown"

            date_str = order.created_at.strftime("%d %b %Y, %I:%M %p") if order.created_at else ""

            order_list.append({
                "order_id": order.id,
                "customer_name": customer.full_name if customer else "Unknown",
                "customer_phone": customer.phone if customer else "",
                "items_summary": order.items_summary,
                "total_amount": order.total_amount,
                "status": order.status,
                "created_at": date_str,
                "staff_name": staff_name,
                "payment_method": order.payment_method
            })

        return jsonify({"status": "success", "orders": order_list})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500