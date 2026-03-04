from flask import Blueprint, request, jsonify
from models import db, Order, DeliveryStaff, Stall
import random

approve_order_bp = Blueprint('approve_order', __name__)

@approve_order_bp.route('/api/owner/approve_order', methods=['POST'])
def approve_order():
    data = request.get_json()
    order_id = data.get('order_id')
    staff_id_code = data.get('staff_id_code', "") # Can be empty for Auto-Dispatch
    is_paid = data.get('is_paid')

    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({"status": "error", "message": "Order not found"}), 404

        stall = Stall.query.get(order.stall_id)
        prefix = stall.stall_prefix if stall else ""

        # Check if this is a late manual assignment from the Preparing tab
        is_late_assignment = (order.status == 'Preparing')

        assigned_staff = None

        if staff_id_code:
            # 1. MANUAL ASSIGNMENT (Owner clicked "Assign Staff" from Preparing tab)
            assigned_staff = DeliveryStaff.query.filter_by(staff_id_code=staff_id_code).first()
            if not assigned_staff:
                return jsonify({"status": "error", "message": "Staff not found"}), 404
        elif not is_late_assignment:
            # 2. AUTO-DISPATCH (Owner just clicked Approve)
            # Finds the first available free staff member for this stall prefix
            assigned_staff = DeliveryStaff.query.filter(
                DeliveryStaff.staff_id_code.like(f"{prefix}%"),
                DeliveryStaff.status == 'Free',
                DeliveryStaff.is_present == True
            ).first()

        # Only update payment & generate PIN if this is the FIRST time approving
        if not is_late_assignment:
            order.status = 'Preparing'
            order.payment_status = 'Paid' if is_paid else 'Unpaid'
            order.payment_method = 'Online' if is_paid else 'Handcash'
            code = f"P-{random.randint(1000, 9999)}"
            order.verification_code = code

        # Link the staff if we found one (either auto or manual)
        if assigned_staff:
            order.delivery_staff_id = assigned_staff.id
            assigned_staff.status = 'Working'
            msg = "Staff Assigned & Ready for Dispatch!" if is_late_assignment else f"Approved & Auto-Assigned to {assigned_staff.staff_id_code}!"
        else:
            msg = "Order Approved! (No staff free right now, assign later in Preparing tab)"

        db.session.commit()
        return jsonify({
            "status": "success", 
            "message": msg,
            "verification_code": order.verification_code
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500