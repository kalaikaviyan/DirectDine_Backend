from flask import Blueprint, request, jsonify
from models import db, Order

reject_order_bp = Blueprint('reject_order', __name__)

@reject_order_bp.route('/api/owner/reject_order', methods=['POST'])
def reject_order():
    data = request.get_json()
    try:
        order = Order.query.get(data.get('order_id'))
        if order:
            order.status = 'Canceled' # This triggers the Home Page Rejected Counter!
            db.session.commit()
            return jsonify({"status": "success", "message": "Order Rejected"})
        return jsonify({"status": "error", "message": "Order not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500