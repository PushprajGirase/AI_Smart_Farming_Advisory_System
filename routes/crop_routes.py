"""
Crop Recommendation API Routes
"""
from flask import Blueprint, request, jsonify

crop_bp = Blueprint('crop', __name__)

# Service will be injected from app.py
crop_service = None


def init_crop_routes(service):
    """Initialize with crop service instance"""
    global crop_service
    crop_service = service


@crop_bp.route('/recommend', methods=['POST'])
def recommend_crop():
    """
    POST /api/crop/recommend
    
    Request body (JSON):
    {
        "N": 80,          // Nitrogen (0-140)
        "P": 45,          // Phosphorus (0-145)
        "K": 40,          // Potassium (0-205)
        "temperature": 25, // Celsius
        "humidity": 80,    // Percentage
        "ph": 6.5,        // pH value (3.5-9.5)
        "rainfall": 200    // mm
    }
    
    Returns: Top 3 crop recommendations with confidence
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "status": "error",
                "error": "No data provided. Send JSON with N, P, K, temperature, humidity, ph, rainfall"
            }), 400
        
        # Validate required fields
        required_fields = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
        missing = [f for f in required_fields if f not in data]
        if missing:
            return jsonify({
                "status": "error",
                "error": f"Missing fields: {', '.join(missing)}"
            }), 400
        
        # Validate ranges
        validations = {
            'N': (0, 200, "Nitrogen"),
            'P': (0, 200, "Phosphorus"),
            'K': (0, 300, "Potassium"),
            'temperature': (-10, 55, "Temperature"),
            'humidity': (0, 100, "Humidity"),
            'ph': (0, 14, "pH"),
            'rainfall': (0, 500, "Rainfall")
        }
        
        for field, (min_val, max_val, name) in validations.items():
            val = float(data[field])
            if val < min_val or val > max_val:
                return jsonify({
                    "status": "error",
                    "error": f"{name} should be between {min_val} and {max_val}"
                }), 400
        
        # Get language preference
        language = data.get('language', 'hi')
        top_n = data.get('top_n', 3)
        
        # Get prediction
        result = crop_service.predict(data, top_n=top_n, language=language)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result), 200
    
    except ValueError as e:
        return jsonify({"status": "error", "error": f"Invalid number format: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500


@crop_bp.route('/info/<crop_name>', methods=['GET'])
def get_crop_info(crop_name):
    """Get detailed info about a specific crop"""
    from utils.helpers import get_crop_info as fetch_info
    language = request.args.get('language', 'hi')
    info = fetch_info(crop_name, language)
    return jsonify({"status": "success", "crop": crop_name, "info": info}), 200
