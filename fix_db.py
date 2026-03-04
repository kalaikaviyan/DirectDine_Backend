from app import app
from models import db
from sqlalchemy import text

with app.app_context():
    try:
        # This will safely add the missing columns to your existing stalls table!
        db.session.execute(text("ALTER TABLE stalls ADD COLUMN is_open BOOLEAN DEFAULT FALSE;"))
        db.session.execute(text("ALTER TABLE stalls ADD COLUMN shop_open_time VARCHAR(50) DEFAULT '09:00 AM - 10:00 PM';"))
        db.session.execute(text("ALTER TABLE stalls ADD COLUMN delivery_time VARCHAR(50) DEFAULT '10:00 AM - 09:30 PM';"))
        db.session.execute(text("ALTER TABLE stalls ADD COLUMN breakfast_time VARCHAR(50) DEFAULT '08:00 AM - 11:30 AM';"))
        db.session.execute(text("ALTER TABLE stalls ADD COLUMN lunch_time VARCHAR(50) DEFAULT '12:00 PM - 03:30 PM';"))
        db.session.execute(text("ALTER TABLE stalls ADD COLUMN dinner_time VARCHAR(50) DEFAULT '07:00 PM - 10:00 PM';"))
        db.session.commit()
        print("SUCCESS: Database columns added perfectly!")
    except Exception as e:
        print("Note: Columns might already exist. Error details:", e)