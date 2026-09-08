"""
Weather Alert API Routes
"""
from flask import Blueprint, request, jsonify

weather_bp = Blueprint('weather', __name__)

# Service will be injected from app.py
weather_service = None


def init_weather_routes(service):
    """Initialize with weather service instance"""
    global weather_service
    weather_service = service


@weather_bp.route('/<city>', methods=['GET'])
def get_weather(city):
    """
    GET /api/weather/<city>
    
    Query params:
        - language: 'hi' (default) or 'en'
    
    Returns: Current weather with farming tips
    """
    try:
        language = request.args.get('language', 'hi')
        result = weather_service.get_current_weather(city, language=language)
        
        if result.get("status") == "error":
            return jsonify(result), 500
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500


@weather_bp.route('/<city>/forecast', methods=['GET'])
def get_forecast(city):
    """
    GET /api/weather/<city>/forecast
    
    Returns: 5-day weather forecast
    """
    try:
        language = request.args.get('language', 'hi')
        result = weather_service.get_forecast(city, language=language)
        
        if result.get("status") == "error":
            return jsonify(result), 500
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500
