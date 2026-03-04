from flask import Blueprint, request, jsonify
from models import db, Review, User

add_review_bp = Blueprint('add_review', __name__)

@add_review_bp.route('/api/user/add_review', methods=['POST'])
def add_review():
    data = request.get_json()
    
    new_review = Review(
        stall_id=data.get('stall_id'),
        user_id=data.get('user_id'),
        user_name=data.get('user_name'),
        rating=data.get('rating'),
        comment=data.get('comment')
    )
    
    try:
        db.session.add(new_review)
        db.session.commit()
        return jsonify({"status": "success", "message": "Review added!"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# NEW ROUTE: EDIT REVIEW
@add_review_bp.route('/api/user/edit_review', methods=['POST'])
def edit_review():
    data = request.get_json()
    review_id = data.get('review_id')
    user_name = data.get('user_name')
    
    review = Review.query.filter_by(id=review_id, user_name=user_name).first()
    if review:
        review.rating = data.get('rating')
        review.comment = data.get('comment')
        db.session.commit()
        return jsonify({"status": "success", "message": "Review updated!"})
    
    return jsonify({"status": "error", "message": "Review not found or unauthorized"}), 404

# NEW ROUTE: DELETE REVIEW
@add_review_bp.route('/api/user/delete_review', methods=['POST'])
def delete_review():
    data = request.get_json()
    review_id = data.get('review_id')
    user_name = data.get('user_name')
    
    review = Review.query.filter_by(id=review_id, user_name=user_name).first()
    if review:
        db.session.delete(review)
        db.session.commit()
        return jsonify({"status": "success", "message": "Review deleted!"})
        
    return jsonify({"status": "error", "message": "Review not found or unauthorized"}), 404