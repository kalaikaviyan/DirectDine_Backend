from flask import Blueprint, request, jsonify
from models import db, MenuItem

toggle_stock_bp = Blueprint('toggle_stock', __name__)

@toggle_stock_bp.route('/api/owner/toggle_stock', methods=['POST'])
def toggle_stock():
    data = request.get_json()
    item_id = data.get('item_id')
    in_stock = data.get('in_stock')

    try:
        item = MenuItem.query.get(item_id)
        if item:
            item.in_stock = in_stock
            db.session.commit()
            return jsonify({"status": "success", "message": "Stock updated"})
        return jsonify({"status": "error", "message": "Item not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500