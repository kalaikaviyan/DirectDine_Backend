from flask import Blueprint, request, jsonify
from models import db, Order

dispatch_order_bp = Blueprint('dispatch_order', __name__)

@dispatch_order_bp.route('/api/owner/dispatch_order', methods=['POST'])
def dispatch_order():
    data = request.get_json()
    try:
        order = Order.query.get(data.get('order_id'))
        if order:
            order.status = 'Out_for_Delivery'
            db.session.commit()
            return jsonify({"status": "success", "message": "Order Dispatched"})
        return jsonify({"status": "error", "message": "Order not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500