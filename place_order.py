from flask import Blueprint, request, jsonify
from models import db, Order

place_order_bp = Blueprint('place_order', __name__)

@place_order_bp.route('/api/user/place_order', methods=['POST'])
def place_order():
    data = request.get_json()
    
    try:
        # STRICT TYPE CASTING FIX: Forcing Android strings into Python/MySQL Ints & Floats
        new_order = Order(
            user_id=int(data.get('user_id')), 
            stall_id=int(data.get('stall_id')),
            items_summary=data.get('items_summary'),
            total_amount=float(data.get('total_amount')),
            delivery_address=data.get('delivery_address'),
            delivery_lat=data.get('delivery_lat'), # <--- ADDED
            delivery_lng=data.get('delivery_lng'), # <--- ADDED
            special_request=data.get('special_request', ''), 
            order_type=data.get('order_type'),
            status='Pending' 
        )
        db.session.add(new_order)
        db.session.commit()
        return jsonify({"status": "success", "message": "Order sent to Owner!", "order_id": new_order.id})
        
    except Exception as e:
        db.session.rollback() # CRITICAL: Prevents the database from locking up during a crash
        # Printing the error to your VS Code terminal so we can see exact SQL errors
        print(f"Checkout Error: {str(e)}") 
        return jsonify({"status": "error", "message": str(e)}), 500