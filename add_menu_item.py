from flask import Blueprint, request, jsonify
from models import db, MenuItem
import base64
import uuid
import os

add_menu_item_bp = Blueprint('add_menu_item', __name__)

@add_menu_item_bp.route('/api/owner/add_menu_item', methods=['POST'])
def add_item():
    data = request.get_json()
    
    # Handle Image Upload - BULLETPROOF DECODE
    image_url = None
    if 'image_base64' in data and data['image_base64']:
        try:
            raw_b64 = data['image_base64']
            if ',' in raw_b64:
                raw_b64 = raw_b64.split(',')[1] # Remove any header data
            # Strip hidden newlines/spaces injected by Android Base64 encoder
            raw_b64 = raw_b64.replace('\n', '').replace('\r', '').strip()
            
            image_data = base64.b64decode(raw_b64)
            filename = f"item_{uuid.uuid4().hex[:8]}.jpg"
            filepath = os.path.join('uploads', filename)
            with open(filepath, 'wb') as f:
                f.write(image_data)
                
            image_url = f"uploads/{filename}" 
            
        except Exception as e:
            print("Image save error:", e)

    new_item = MenuItem(
        stall_id=data.get('stall_id'),
        name=data.get('name'),
        price=float(data.get('price')),
        type=data.get('type'),
        portion=data.get('portion'),
        is_special=data.get('is_special', False),
        in_stock=data.get('in_stock', True),
        image_url=image_url
    )
    
    try:
        db.session.add(new_item)
        db.session.commit()
        return jsonify({
            "status": "success", 
            "message": "Item added!",
            "item_id": new_item.id,
            "image_url": new_item.image_url
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500