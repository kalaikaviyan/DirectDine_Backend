from flask import Blueprint, request, jsonify
from models import db, Order
from datetime import datetime

dashboard_stats_bp = Blueprint('dashboard_stats', __name__)

@dashboard_stats_bp.route('/api/owner/get_dashboard_stats', methods=['POST'])
def get_stats():
    data = request.get_json()
    stall_id = data.get('stall_id')

    # Get today's date (Midnight to Midnight)
    today = datetime.utcnow().date()

    try:
        # Count all non-Pending, non-Canceled orders for today
        approved_count = Order.query.filter(
            Order.stall_id == stall_id,
            db.func.date(Order.created_at) == today,
            Order.status.in_(['Preparing', 'Out_for_Delivery', 'Delivered'])
        ).count()

        # Count all Canceled/Rejected orders for today
        rejected_count = Order.query.filter(
            Order.stall_id == stall_id,
            db.func.date(Order.created_at) == today,
            Order.status == 'Canceled' # You can expand this if you add a specific 'Rejected' state
        ).count()

        return jsonify({
            "status": "success",
            "approved_today": approved_count,
            "rejected_today": rejected_count
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500