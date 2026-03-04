from flask import Blueprint, request, jsonify
from models import db, DeliveryStaff, User, Stall

fetch_staff_bp = Blueprint('fetch_free_staff', __name__)

@fetch_staff_bp.route('/fetch_free_staff', methods=['POST'])
def fetch_free_staff():
    data = request.get_json()
    owner_id = data.get('owner_id')

    # 1. Fetch the unique prefix for this stall owner
    stall = Stall.query.filter_by(owner_id=owner_id).first()
    if not stall or not stall.stall_prefix:
        return jsonify({"status": "error", "message": "Stall prefix not set. Add staff first."})

    prefix = stall.stall_prefix

    # 2. Fetch staff matching the PREFIX (e.g., AL%) and join User table to get their real name
    free_staff = db.session.query(DeliveryStaff, User).join(
        User, DeliveryStaff.user_id == User.id
    ).filter(
        DeliveryStaff.staff_id_code.like(f"{prefix}%"),
        DeliveryStaff.status == 'Free'
    ).all()

    if free_staff:
        staff_list = [{"name": user.full_name, "staff_id": staff.staff_id_code} for staff, user in free_staff]
        return jsonify({"status": "success", "staff": staff_list})
    
    return jsonify({"status": "error", "message": f"No free staff found for prefix '{prefix}'"})