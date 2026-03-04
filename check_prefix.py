from flask import Blueprint, request, jsonify
from models import Stall

check_prefix_bp = Blueprint('check_prefix', __name__)

@check_prefix_bp.route('/check_prefix', methods=['POST'])
def check_prefix():
    data = request.get_json()
    owner_id = data.get('owner_id')

    if not owner_id:
        return jsonify({"status": "error", "message": "Owner ID required"})

    # Check if the stall exists and has a prefix
    stall = Stall.query.filter_by(owner_id=owner_id).first()

    if stall and stall.stall_prefix:
        return jsonify({"status": "success", "has_prefix": True, "prefix": stall.stall_prefix})
    else:
        return jsonify({"status": "success", "has_prefix": False})