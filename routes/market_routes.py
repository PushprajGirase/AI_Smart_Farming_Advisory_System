"""
Market Price API Routes
"""
from flask import Blueprint, request, jsonify

market_bp = Blueprint('market', __name__)

# Service will be injected from app.py
market_service = None


def init_market_routes(service):
    """Initialize with market service instance"""
    global market_service
    market_service = service


@market_bp.route('/<crop>', methods=['GET'])
def get_prices(crop):
    """
    GET /api/market/<crop>
    
    Query params:
        - state: Indian state name (default: Maharashtra)
        - language: 'hi' or 'en' (default: 'hi')
    
    Returns: Latest mandi prices for the crop
    """
    try:
        state = request.args.get('state', 'Maharashtra')
        language = request.args.get('language', 'hi')
        
        result = market_service.get_prices(crop, state=state, language=language)
        
        if result.get("status") == "error":
            return jsonify(result), 500
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500


@market_bp.route('/all', methods=['GET'])
def get_all_prices():
    """
    GET /api/market/all
    
    Returns: Prices for all major crops in the state
    """
    try:
        state = request.args.get('state', 'Maharashtra')
        language = request.args.get('language', 'hi')
        
        result = market_service.get_all_crops_prices(state=state, language=language)
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500
