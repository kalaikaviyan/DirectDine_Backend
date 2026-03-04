from flask import Blueprint, request, jsonify
from models import db, Stall

store_status_bp = Blueprint('store_status', __name__)

@store_status_bp.route('/api/owner/update_status', methods=['POST'])
def update_status():
    data = request.get_json()
    stall_id = data.get('stall_id')
    is_open = data.get('is_open')
    
    stall = Stall.query.get(stall_id)
    if stall:
        stall.is_open = is_open
        db.session.commit()
        return jsonify({"status": "success", "message": "Store status updated!"})
        
    return jsonify({"status": "error", "message": "Stall not found"})