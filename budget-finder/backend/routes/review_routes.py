"""
Review routes for managing budget reviews in a Flask application.
These routes allow users to add, delete, and retrieve reviews for budgets.
"""
from flask import Blueprint, request, jsonify
from database_utils import (
    add_budget_review,
    delete_budget_review,
    get_budget_reviews,
    get_specific_budget_review,
    get_average_rating
)
from decorators import check_required_token
from socket_handler import socketio

review_bp = Blueprint('review', __name__) # Review Blueprint

@review_bp.route('/api/add_review', methods=['POST'])
@check_required_token
def add_review_route(reviewer_email):
    """
    Adds a review for a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
            - 'rating': Rating given by the reviewer (1-5).
            - 'text': Review text.
    Returns:
        201 Created: If the review was added successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    rating = data.get('rating')
    text = data.get('text')
    if not budget_name or not owner_email or rating is None or text is None:
        return jsonify({'error': "Missing required fields"}), 400

    add_budget_review(owner_email, budget_name, reviewer_email, rating, text)

    # Socket.io event to notify clients about the review update
    socketio.emit('review_updated', {
        'budget_name': budget_name,
        'owner_email': owner_email
    }, room=f'{owner_email}:{budget_name}')
    return jsonify({'message': "Review submitted successfully"}), 201

@review_bp.route('/api/delete_review', methods=['DELETE'])
@check_required_token
def delete_review_route(reviewer_email):
    """
    Deletes a review for a specific budget.
    Requires:
        'Authorization' header with a valid token.
        JSON body with:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: If the review was deleted successfully.
        400 Bad Request: If token or required fields are missing.
        401 Unauthorized: If the token is invalid.
        403 Forbidden: If the user is not authorized to delete this review.
    """
    data = request.get_json()
    budget_name = data.get('budget_name')
    owner_email = data.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing required fields"}), 400

    deleted = delete_budget_review(owner_email, budget_name, reviewer_email)
    if deleted:
        # Socket.io event to notify clients about the review update
        socketio.emit('review_deleted', {
            'budget_name': budget_name,
            'owner_email': owner_email
        }, to=f'{owner_email}:{budget_name}')
        return jsonify({'message': "Review deleted successfully"}), 200

    return jsonify({'error': "You are not authorized to delete this review"}), 403

@review_bp.route('/api/get_reviews', methods=['GET'])
def get_reviews_route():
    """
    Retrieves all reviews for a specific budget.
    Requires:
        Query parameters:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: A list of reviews.
        400 Bad Request: If required parameters are missing.
        404 Not Found: If the budget does not exist or is not public.
    """
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    reviews = get_budget_reviews(owner_email, budget_name)
    return jsonify({'message': "Reviews retrieved successfully", 'reviews': reviews}), 200

@review_bp.route('/api/get_review', methods=['GET'])
@check_required_token
def get_review_route(reviewer_email):
    """
    Retrieves a specific review for a budget.
    Requires:
        'Authorization' header with a valid token.
        Query parameters:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: The review details.
        400 Bad Request: If token or parameters are missing.
        401 Unauthorized: If the token is invalid.
        404 Not Found: If the review does not exist.
    """
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    review = get_specific_budget_review(owner_email, budget_name, reviewer_email)
    if review:
        return jsonify({'message': "Review retrieved successfully", 'review': review}), 200

    return jsonify({'error': "Review not found"}), 404

@review_bp.route('/api/get_average_rating', methods=['GET'])
def get_average_rating_route():
    """
    Retrieves the average rating for a specific budget.
    Requires:
        Query parameters:
            - 'budget_name': Name of the budget.
            - 'owner_email': Email of the budget owner.
    Returns:
        200 OK: The average rating.
        400 Bad Request: If required parameters are missing.
        404 Not Found: If the budget does not exist or is not public.
    """
    budget_name = request.args.get('budget_name')
    owner_email = request.args.get('owner_email')
    if not budget_name or not owner_email:
        return jsonify({'error': "Missing budget name or owner email"}), 400

    rating = get_average_rating(owner_email, budget_name)
    return jsonify({'average_rating': rating}), 200
