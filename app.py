from flask import Flask, send_from_directory
from models import db
import os

# Import your separate files
from signup import signup_bp
from login import login_bp
from add_delivery_man import add_staff_bp
from fetch_free_staff import fetch_staff_bp
from register_stall import register_stall_bp
from check_prefix import check_prefix_bp
from fetch_stalls import fetch_stalls_bp
from fetch_stall_menu import fetch_menu_bp
from add_review import add_review_bp
from toggle_favorite import toggle_favorite_bp
from place_order import place_order_bp
from update_store_status import store_status_bp
from store_timings import store_timings_bp
from add_menu_item import add_menu_item_bp
from fetch_owner_menu import fetch_owner_menu_bp
from edit_delete_menu import edit_delete_menu_bp
from fetch_owner_orders import fetch_owner_orders_bp
from approve_order import approve_order_bp
from dashboard_stats import dashboard_stats_bp
from reject_order import reject_order_bp
from dispatch_order import dispatch_order_bp
from toggle_stock import toggle_stock_bp
from fetch_user_orders import fetch_user_orders_bp
from hide_order import hide_order_bp
from delivery_api import delivery_bp
from tracking_api import tracking_bp
from ledger_api import ledger_bp
from manage_staff_api import manage_staff_bp
from user_profile_api import user_profile_bp
from address_api import address_bp
from owner_profile_api import owner_profile_bp
from cancel_order_api import cancel_order_bp
from clear_refund_api import clear_refund_bp
from ai_context_api import ai_context_bp


app = Flask(__name__)
app.secret_key = 'directdine_secret_key'
# Connect to XAMPP MySQL (Make sure XAMPP is running!)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:12345@localhost/directdine'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db.init_app(app)

# Register the separate files so Flask knows they exist
app.register_blueprint(signup_bp)
app.register_blueprint(login_bp)
app.register_blueprint(add_staff_bp)
app.register_blueprint(fetch_staff_bp)
app.register_blueprint(register_stall_bp)
app.register_blueprint(check_prefix_bp)
app.register_blueprint(fetch_stalls_bp)
app.register_blueprint(fetch_menu_bp)
app.register_blueprint(add_review_bp)
app.register_blueprint(toggle_favorite_bp)
app.register_blueprint(place_order_bp)
app.register_blueprint(store_status_bp)
app.register_blueprint(store_timings_bp)
app.register_blueprint(add_menu_item_bp)
app.register_blueprint(fetch_owner_menu_bp)
app.register_blueprint(edit_delete_menu_bp)
app.register_blueprint(fetch_owner_orders_bp)
app.register_blueprint(approve_order_bp)
app.register_blueprint(dashboard_stats_bp)
app.register_blueprint(reject_order_bp)
app.register_blueprint(dispatch_order_bp)
app.register_blueprint(toggle_stock_bp)
app.register_blueprint(fetch_user_orders_bp)
app.register_blueprint(hide_order_bp)
app.register_blueprint(tracking_bp)
app.register_blueprint(delivery_bp)
app.register_blueprint(ledger_bp)
app.register_blueprint(manage_staff_bp)
app.register_blueprint(user_profile_bp)
app.register_blueprint(address_bp)
app.register_blueprint(owner_profile_bp)
app.register_blueprint(cancel_order_bp)
app.register_blueprint(clear_refund_bp)
app.register_blueprint(ai_context_bp)



# NEW: Route to serve uploaded images to Android
@app.route('/uploads/<filename>')
def serve_image(filename):
    return send_from_directory('uploads', filename)

# Create tables in phpMyAdmin if they don't exist yet
with app.app_context():
    db.create_all()
    # Ensure uploads directory exists
    if not os.path.exists('uploads'):
        os.makedirs('uploads')

if __name__ == '__main__':
    # host='0.0.0.0' allows your Android phone/emulator to connect
    app.run(debug=True, host='0.0.0.0', port=5000)