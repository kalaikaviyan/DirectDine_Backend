from flask import Blueprint, request, jsonify
from models import db, Order, Stall, User, DeliveryStaff
from datetime import datetime

cancel_order_bp = Blueprint('cancel_order_api', __name__)

@cancel_order_bp.route('/api/user/cancel_order', methods=['POST'])
def cancel_order():
    data = request.get_json()
    order_id = data.get('order_id')
    user_id = data.get('user_id')

    try:
        order = Order.query.get(order_id)
        if not order or order.user_id != user_id:
            return jsonify({"status": "error", "message": "Invalid order"}), 404

        # NEW: Allow cancellation during Out_for_Delivery for the 30-min rule
        if order.status not in ['Pending', 'Preparing', 'Out_for_Delivery']:
            return jsonify({"status": "error", "message": "Order cannot be canceled at this stage."}), 400

        stall = Stall.query.get(order.stall_id)
        is_paid_online = (order.payment_status == 'Paid')
        refund_amount = 0.0

        # SMART REFUND MATH
        time_diff = datetime.utcnow() - order.created_at
        minutes_passed = time_diff.total_seconds() / 60.0

        if is_paid_online:
            if order.status == 'Out_for_Delivery':
                if minutes_passed > 30:
                    # Driver is excessively late (30+ mins). User gets 100% Refund!
                    refund_amount = order.total_amount
                    stall.has_pending_refund = True
                    stall.refund_amount_due = float(stall.refund_amount_due or 0.0) + refund_amount
                else:
                    # User canceled while driver is on the way (not late yet). 0% Refund! Food is wasted.
                    refund_amount = 0.0
            elif order.status == 'Preparing':
                # 50% Penalty for wasted food
                penalty = order.total_amount * 0.5
                refund_amount = order.total_amount - penalty
                stall.has_pending_refund = True
                stall.refund_amount_due = float(stall.refund_amount_due or 0.0) + refund_amount
            elif order.status == 'Pending':
                # 100% Refund, food not started yet
                refund_amount = order.total_amount
                stall.has_pending_refund = True
                stall.refund_amount_due = float(stall.refund_amount_due or 0.0) + refund_amount

        # RETURN TO STALL LOGIC
        if order.status == 'Out_for_Delivery' and order.delivery_staff_id:
            staff = DeliveryStaff.query.get(order.delivery_staff_id)
            if staff:
                staff.status = 'Returning' # Force driver to return the food!

        order.status = 'Canceled'
        order.cancellation_reason = 'User Canceled'
        order.cancellation_time = datetime.utcnow()

        db.session.commit()
        return jsonify({
            "status": "success",
            "message": f"Order canceled. Refund to be processed: ₹{refund_amount}",
            "refund_amount": refund_amount
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500