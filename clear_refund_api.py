from flask import Blueprint, request, jsonify
from models import db, Stall

clear_refund_bp = Blueprint('clear_refund_api', __name__)

@clear_refund_bp.route('/api/owner/clear_refund', methods=['POST'])
def clear_refund():
    data = request.get_json()
    stall_id = data.get('stall_id')
    utr_number = data.get('utr_number')

    if not stall_id or not utr_number:
        return jsonify({"status": "error", "message": "Stall ID and UTR Number are required."}), 400

    if len(utr_number) < 8:
        return jsonify({"status": "error", "message": "Invalid UTR. Please enter a valid Transaction ID."}), 400

    try:
        stall = Stall.query.get(stall_id)
        if not stall:
            return jsonify({"status": "error", "message": "Stall not found"}), 404

        # Unlock the account and clear the debt
        stall.has_pending_refund = False
        stall.refund_amount_due = 0.0

        # Note: You could log the UTR number in a 'Refunds' table here if you wanted a permanent record!

        db.session.commit()
        return jsonify({"status": "success", "message": "Refund verified! Your account is unlocked."})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500