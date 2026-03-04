from flask import Blueprint, request, jsonify
from models import db, Order, DeliveryStaff, SettlementHistory, User # <-- Ensure User is imported here!
from sqlalchemy import func # <--- ADD THIS LINE!

ledger_bp = Blueprint('ledger_api', __name__)

# --- API 1: Fetch active cash & history log ---
@ledger_bp.route('/api/ledger/get_active_cash', methods=['POST'])
def get_active_cash():
    data = request.get_json()
    # Notice we use the internal staff.id from the DB, not the "AD123" code here
    staff_id = data.get('staff_id') 
    
    try:
        # Calculate Unsettled Handcash
        total_cash = db.session.query(func.sum(Order.total_amount)).filter(
            Order.delivery_staff_id == staff_id,
            Order.status == 'Delivered',
            Order.payment_method == 'Handcash',
            Order.is_settled == False
        ).scalar() or 0.0

        # Fetch recent order log for the Delivery UI
        recent_orders = Order.query.filter(
            Order.delivery_staff_id == staff_id,
            Order.status == 'Delivered'
        ).order_by(Order.created_at.desc()).limit(30).all()

        log = [{
            "order_id": o.id,
            "amount": o.total_amount,
            "method": o.payment_method,
            "date": o.created_at.strftime("%I:%M %p"),
            "is_settled": o.is_settled
        } for o in recent_orders]

        total_deliveries = len(recent_orders)

        return jsonify({
            "status": "success",
            "active_cash": total_cash,
            "total_deliveries": total_deliveries,
            "log": log
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# --- API 2: Owner executes the settlement ---
@ledger_bp.route('/api/ledger/settle_cash', methods=['POST'])
def settle_cash():
    data = request.get_json()
    owner_id = data.get('owner_id')
    staff_id = data.get('staff_id')
    expense_reason = data.get('expense_reason', "")
    expense_amount = float(data.get('expense_amount', 0.0))

    try:
        # 1. Find all unsettled handcash orders for this staff
        unsettled_orders = Order.query.filter(
            Order.delivery_staff_id == staff_id,
            Order.status == 'Delivered',
            Order.payment_method == 'Handcash',
            Order.is_settled == False
        ).all()

        total_cash = sum(order.total_amount for order in unsettled_orders)
        
        if total_cash <= 0:
            return jsonify({"status": "error", "message": "No cash to settle!"})

        net_amount = total_cash - expense_amount

        # 2. Mark them as settled (Zeroes out the active balance)
        for order in unsettled_orders:
            order.is_settled = True

        # 3. Save to Permanent Ledger
        new_settlement = SettlementHistory(
            owner_id=owner_id,
            staff_id=staff_id,
            total_cash_collected=total_cash,
            expense_reason=expense_reason,
            expense_amount=expense_amount,
            net_amount_handed_over=net_amount
        )
        db.session.add(new_settlement)
        db.session.commit()

        return jsonify({
            "status": "success", 
            "message": "Settlement Complete! Ledger Locked.", 
            "net_amount": net_amount
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
@ledger_bp.route('/api/ledger/get_all_staff_balances', methods=['POST'])
def get_all_staff_balances():
    data = request.get_json()
    owner_id = data.get('owner_id')
    try:
        staff_members = DeliveryStaff.query.filter_by(owner_id=owner_id).all()
        staff_list = []
        for staff in staff_members:
            user = User.query.get(staff.user_id)
            if not user: continue
            
            # Calculate active cash dynamically
            total_cash = db.session.query(func.sum(Order.total_amount)).filter(
                Order.delivery_staff_id == staff.id,
                Order.status == 'Delivered',
                Order.payment_method == 'Handcash',
                Order.is_settled == False
            ).scalar() or 0.0
            
            staff_list.append({
                "id": staff.id, # Internal ID for DB settlement
                "staff_id_code": staff.staff_id_code,
                "name": user.full_name,
                "phone": user.phone,
                "email": user.email,
                "active_cash": total_cash,
                "is_present": staff.is_present,         # NEW
                "photo_url": user.profile_image_url     # NEW
            })
        return jsonify({"status": "success", "staff": staff_list})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500