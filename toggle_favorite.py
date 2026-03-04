from flask import Blueprint, request, jsonify
from models import db, Favorite

# FIXED: Renamed to toggle_favorite_bp
toggle_favorite_bp = Blueprint('favorites', __name__)

@toggle_favorite_bp.route('/api/user/toggle_favorite', methods=['POST'])
def toggle_favorite():
    data = request.get_json()
    user_id = data.get('user_id')
    stall_id = data.get('stall_id')
    
    existing = Favorite.query.filter_by(user_id=user_id, stall_id=stall_id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        return jsonify({"status": "removed"})
    else:
        new_fav = Favorite(user_id=user_id, stall_id=stall_id)
        db.session.add(new_fav)
        db.session.commit()
        return jsonify({"status": "added"})

@toggle_favorite_bp.route('/api/user/get_favorites', methods=['POST'])
def get_favorites():
    data = request.get_json()
    user_id = data.get('user_id')
    
    favs = Favorite.query.filter_by(user_id=user_id).all()
    return jsonify({"status": "success", "favorites": [f.stall_id for f in favs]})