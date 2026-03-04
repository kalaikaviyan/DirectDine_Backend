from flask import Blueprint, request, jsonify
from models import db, Stall, MenuItem, Review, Favorite, User
from datetime import datetime
from sqlalchemy.sql import func

fetch_menu_bp = Blueprint('fetch_menu', __name__)

def parse_slot(slot_str, default_start, default_end):
    if not slot_str or "-" not in slot_str:
        return default_start, default_end
    try:
        start_str, end_str = slot_str.split("-")
        t_start = datetime.strptime(start_str.strip(), "%I:%M %p")
        t_end = datetime.strptime(end_str.strip(), "%I:%M %p")
        return t_start.hour + (t_start.minute / 60.0), t_end.hour + (t_end.minute / 60.0)
    except:
        return default_start, default_end

@fetch_menu_bp.route('/api/user/stall_menu', methods=['POST'])
def get_stall_menu():
    data = request.get_json()
    stall_id = data.get('stall_id')
    user_id = data.get('user_id')

    if not stall_id:
        return jsonify({"status": "error", "message": "Stall ID required"}), 400

    try:
        stall = Stall.query.get(stall_id)
        if not stall:
            return jsonify({"status": "error", "message": "Stall not found"}), 404

        owner = User.query.get(stall.owner_id)
        phone_to_call = owner.phone if owner else ""

        avg_rating = db.session.query(func.avg(Review.rating)).filter(Review.stall_id == stall_id).scalar()
        avg_rating = round(avg_rating, 1) if avg_rating else 0.0
        
        is_favorite = False
        if user_id:
            fav = Favorite.query.filter_by(user_id=user_id, stall_id=stall_id).first()
            if fav: is_favorite = True

        now = datetime.now()
        time_now = now.hour + (now.minute / 60.0) 
        
        t_start, t_end = parse_slot(stall.breakfast_time, 8.0, 11.5)
        l_start, l_end = parse_slot(stall.lunch_time, 12.0, 15.5)
        e_start, e_end = parse_slot(stall.evening_time, 16.0, 18.5)
        d_start, d_end = parse_slot(stall.dinner_time, 19.0, 22.0)
        del_start, del_end = parse_slot(stall.delivery_time, 10.0, 21.5)

        current_type = "Tiffin" 
        search_type = "Tiffin" 
        transition_message = None
        is_locked = False

        if t_start <= time_now < t_end:
            current_type = "Tiffin"
            search_type = "Tiffin"
        elif t_end <= time_now < l_start:
            current_type = "Transitioning"
            search_type = "Lunch" 
            transition_message = f"Transitioning... Reopens for Lunch at {stall.lunch_time.split('-')[0].strip()}"
            is_locked = True
        elif l_start <= time_now < l_end:
            current_type = "Lunch"
            search_type = "Lunch"
        elif l_end <= time_now < e_start:
            current_type = "Transitioning"
            search_type = "Evening"
            transition_message = f"Transitioning... Reopens for Evening Snacks at {stall.evening_time.split('-')[0].strip()}"
            is_locked = True
        elif e_start <= time_now < e_end:
            current_type = "Evening"
            search_type = "Evening"
        elif e_end <= time_now < d_start:
            current_type = "Transitioning"
            search_type = "Dinner"
            transition_message = f"Transitioning... Reopens for Dinner at {stall.dinner_time.split('-')[0].strip()}"
            is_locked = True
        elif d_start <= time_now < d_end:
            current_type = "Dinner"
            search_type = "Dinner"
        else:
            current_type = "Closed"
            search_type = "Tiffin" 
            transition_message = f"Store is currently closed. Opens at {stall.breakfast_time.split('-')[0].strip()}."
            is_locked = True

        if time_now >= del_end:
            is_locked = True
            transition_message = f"Delivery time is over for today (Ended at {stall.delivery_time.split('-')[1].strip()}). Menu is locked."

        # --- THE FIX: STRICT 'AND' LOGIC ---
        # If the schedule says it's open, BUT the owner manually clicked "Offline"
        if not stall.is_open:
            is_locked = True
            transition_message = "Stall Owner has temporarily paused orders."

        special_item = MenuItem.query.filter(MenuItem.stall_id == stall_id, MenuItem.is_special == True, MenuItem.in_stock == True).first()
        menu_items = MenuItem.query.filter(MenuItem.stall_id == stall_id, MenuItem.type.like(f"%{search_type}%"), MenuItem.in_stock == True).all()
        
        menu_list = []
        for item in menu_items:
            menu_list.append({
                "item_id": item.id,
                "name": item.name,
                "price": str(item.price),
                "desc": item.portion, 
                "is_veg": True, 
                "in_stock": item.in_stock,
                "image_url": item.image_url 
            })

        reviews = Review.query.filter_by(stall_id=stall_id).order_by(Review.created_at.desc()).limit(5).all()
        review_list = [{"review_id": r.id, "user": r.user_name, "rating": r.rating, "comment": r.comment} for r in reviews]

        return jsonify({
            "status": "success",
            "stall_data": {
                "name": stall.stall_name,
                "rating": str(avg_rating),
                "is_open": stall.is_open,
                "is_favorite": is_favorite,
                "image_url": stall.stall_image_url,
                "contact_phone": phone_to_call
            },
            "highlight_item": {
                "name": special_item.name,
                "price": str(special_item.price),
                "image_url": special_item.image_url
            } if special_item else None,
            "current_meal_type": current_type, 
            "transition_message": transition_message, 
            "is_locked": is_locked, 
            "menu": menu_list,
            "reviews": review_list
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500