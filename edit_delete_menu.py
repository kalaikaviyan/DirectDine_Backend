from flask import Blueprint, request, jsonify
from models import db, MenuItem
import base64
import uuid
import os

edit_delete_menu_bp = Blueprint('edit_delete_menu', __name__)

@edit_delete_menu_bp.route('/api/owner/delete_menu_item', methods=['POST'])
def delete_item():
    data = request.get_json()
    item = MenuItem.query.get(data.get('item_id'))
    
    if item:
        # PHYSICAL DELETION OF IMAGE
        if item.image_url:
            try:
                file_path = os.path.join(os.getcwd(), item.image_url)
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                print("Error deleting physical file:", e)

        db.session.delete(item)
        db.session.commit()
        return jsonify({"status": "success", "message": "Deleted"})
        
    return jsonify({"status": "error", "message": "Not found"}), 404

@edit_delete_menu_bp.route('/api/owner/edit_menu_item', methods=['POST'])
def edit_item():
    data = request.get_json()
    item = MenuItem.query.get(data.get('item_id'))
    
    if not item:
        return jsonify({"status": "error", "message": "Not found"}), 404

    item.name = data.get('name')
    item.price = float(data.get('price'))
    item.type = data.get('type')
    item.portion = data.get('portion')
    item.is_special = data.get('is_special')
    item.in_stock = data.get('in_stock')

    # Handle image update if a new one was uploaded
    if data.get('image_base64'):
        try:
            # First, delete the OLD image physical file
            if item.image_url:
                old_path = os.path.join(os.getcwd(), item.image_url)
                if os.path.exists(old_path):
                    os.remove(old_path)

            # Decode and save the NEW image
            raw_b64 = data['image_base64']
            if ',' in raw_b64:
                raw_b64 = raw_b64.split(',')[1]
            raw_b64 = raw_b64.replace('\n', '').replace('\r', '').strip()
            
            image_data = base64.b64decode(raw_b64)
            filename = f"item_{uuid.uuid4().hex[:8]}.jpg"
            filepath = os.path.join('uploads', filename)
            with open(filepath, 'wb') as f:
                f.write(image_data)
                
            item.image_url = f"uploads/{filename}"
        except Exception as e:
            print("Image replacement error:", e)

    db.session.commit()
    return jsonify({"status": "success", "message": "Updated"})