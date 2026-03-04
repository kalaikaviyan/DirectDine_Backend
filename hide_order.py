from flask import Blueprint, request, jsonify
from models import db, Order

hide_order_bp = Blueprint('hide_order', __name__)

@hide_order_bp.route('/api/user/hide_order', methods=['POST'])
def hide_order():
    data = request.get_json()
    order_id = data.get('order_id')

    try:
        order = Order.query.get(order_id)
        if order:
            order.is_hidden_by_user = True
            db.session.commit()
            return jsonify({"status": "success", "message": "Order hidden"})
        return jsonify({"status": "error", "message": "Order not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500