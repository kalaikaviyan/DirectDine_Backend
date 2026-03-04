from flask import Blueprint, request, jsonify
from models import MenuItem

fetch_owner_menu_bp = Blueprint('fetch_owner_menu', __name__)

@fetch_owner_menu_bp.route('/api/owner/get_menu', methods=['POST'])
def get_menu():
    data = request.get_json()
    stall_id = data.get('stall_id')
    items = MenuItem.query.filter_by(stall_id=stall_id).all()
    
    menu_list = []
    for item in items:
        menu_list.append({
            "id": item.id,
            "name": item.name,
            "price": str(item.price),
            "type": item.type,
            "portion": item.portion,
            "is_special": item.is_special,
            "in_stock": item.in_stock,
            "image_url": item.image_url
        })
    
    return jsonify({"status": "success", "menu": menu_list})