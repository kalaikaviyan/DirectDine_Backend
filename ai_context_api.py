from flask import Blueprint, jsonify
from models import db, Stall, MenuItem
import traceback
import sys

ai_context_bp = Blueprint('ai_context_api', __name__)

@ai_context_bp.route('/api/user/get_ai_context', methods=['GET'])
def get_ai_context():
    try:
        stalls = Stall.query.all()
        context_data = []

        if not stalls:
            print("AI DEBUG: No stalls found in the database.", file=sys.stderr)
            return jsonify({"status": "success", "context_string": "No stalls are currently registered in the database."})

        for stall in stalls:
            try:
                # Safely grab the ID whether you named the column 'id' or 'stall_id'
                s_id = getattr(stall, 'id', getattr(stall, 'stall_id', None))
                
                # Fetch the menu items for this stall safely
                menu_items = MenuItem.query.filter_by(stall_id=s_id).all()
                menu_list = []
                for item in menu_items:
                    name = getattr(item, 'name', 'Unknown Item')
                    price = getattr(item, 'price', '0')
                    is_veg = "Veg" if getattr(item, 'is_veg', False) else "Non-Veg"
                    menu_list.append(f"{name} (₹{price}, {is_veg})")
                
                menu_str = ", ".join(menu_list) if menu_list else "No menu available"

                # Create a block of text for this specific stall safely
                stall_info = (
                    f"Restaurant Name: {getattr(stall, 'stall_name', 'Unknown')}\n"
                    f"Status: {'Open' if getattr(stall, 'is_open', False) else 'Closed'}\n"
                    f"Timings: Shop Open: {getattr(stall, 'shop_open_time', 'N/A')}, Delivery starts: {getattr(stall, 'delivery_time', 'N/A')}, "
                    f"Breakfast: {getattr(stall, 'breakfast_time', 'N/A')}, Lunch: {getattr(stall, 'lunch_time', 'N/A')}, "
                    f"Snacks: {getattr(stall, 'evening_time', 'N/A')}, Dinner: {getattr(stall, 'dinner_time', 'N/A')}\n"
                    f"Menu Items: {menu_str}\n"
                )
                context_data.append(stall_info)
            except Exception as inner_e:
                print(f"AI DEBUG: Skipping a stall due to parsing error: {str(inner_e)}", file=sys.stderr)
                continue # If one stall is broken, skip it and load the rest!

        # Join all stalls into one massive text block
        full_context_string = "\n---\n".join(context_data)
        
        # Print to Flask console so you know it worked!
        print(f"AI DEBUG: Successfully built context. Length: {len(full_context_string)} characters.", file=sys.stderr)

        return jsonify({
            "status": "success",
            "context_string": full_context_string
        })

    except Exception as e:
        print("AI DEBUG: CRITICAL ERROR IN API:", file=sys.stderr)
        traceback.print_exc()
        return jsonify({"status": "error", "message": str(e)}), 500