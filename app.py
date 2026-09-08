"""
🌾 Smart Farming Advisory System — Main Application
=====================================================
AI-powered platform for Indian farmers providing:
  - Crop recommendations using Random Forest ML
  - Pest/disease detection using CNN (MobileNetV2)
  - Real-time weather alerts with farming tips
  - Market price intelligence from government APIs

Run: python app.py
API Docs: http://localhost:5000/
"""
import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

# Database
from database.db import init_db

# Services
from services.crop_service import CropRecommender
from services.pest_service import PestDetector
from services.weather_service import WeatherService
from services.market_service import MarketService

# Routes
from routes.crop_routes import crop_bp, init_crop_routes
from routes.pest_routes import pest_bp, init_pest_routes
from routes.weather_routes import weather_bp, init_weather_routes
from routes.market_routes import market_bp, init_market_routes
from routes.auth_routes import auth_bp


def create_app():
    """Application factory"""
    app = Flask(__name__, static_folder='static')
    
    # --- Configuration ---
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'smart-farming-2024')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
    
    # --- CORS (allow Flutter app to connect) ---
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # --- Create directories ---
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    # --- Initialize Database ---
    init_db()
    
    # --- Initialize Services ---
    print("\n🌾 Initializing Smart Farming Advisory System...")
    print("=" * 50)
    
    # Crop Recommendation (trains on first run)
    crop_service = CropRecommender()
    init_crop_routes(crop_service)
    
    # Pest Detection (demo mode if no model)
    pest_service = PestDetector()
    init_pest_routes(pest_service)
    
    # Weather Service
    weather_service = WeatherService()
    init_weather_routes(weather_service)
    
    # Market Price Service
    market_service = MarketService()
    init_market_routes(market_service)
    
    print("=" * 50)
    print("✅ All services initialized!\n")
    
    # --- Register Blueprints ---
    app.register_blueprint(crop_bp, url_prefix='/api/crop')
    app.register_blueprint(pest_bp, url_prefix='/api/pest')
    app.register_blueprint(weather_bp, url_prefix='/api/weather')
    app.register_blueprint(market_bp, url_prefix='/api/market')
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    
    # --- Root Route (API Documentation) ---
    @app.route('/')
    def index():
        """Serve the web dashboard or API docs"""
        # If static/index.html exists, serve it
        if os.path.exists(os.path.join(app.static_folder, 'index.html')):
            return send_from_directory(app.static_folder, 'index.html')
        
        # Otherwise, return API documentation
        return jsonify({
            "app": "🌾 Smart Farming Advisory System",
            "version": "1.0.0",
            "status": "running",
            "endpoints": {
                "crop_recommendation": {
                    "url": "POST /api/crop/recommend",
                    "description": "Get crop recommendations based on soil conditions",
                    "body": {
                        "N": "Nitrogen (0-200)",
                        "P": "Phosphorus (0-200)",
                        "K": "Potassium (0-300)",
                        "temperature": "°C (-10 to 55)",
                        "humidity": "% (0-100)",
                        "ph": "pH (0-14)",
                        "rainfall": "mm (0-500)"
                    }
                },
                "pest_detection": {
                    "url": "POST /api/pest/detect",
                    "description": "Detect plant disease from leaf image",
                    "body": "multipart/form-data with 'image' file"
                },
                "weather": {
                    "url": "GET /api/weather/{city}",
                    "description": "Get weather data with farming tips",
                    "example": "/api/weather/Nashik"
                },
                "weather_forecast": {
                    "url": "GET /api/weather/{city}/forecast",
                    "description": "Get 5-day weather forecast"
                },
                "market_prices": {
                    "url": "GET /api/market/{crop}",
                    "description": "Get latest mandi prices",
                    "example": "/api/market/Onion?state=Maharashtra"
                },
                "all_prices": {
                    "url": "GET /api/market/all",
                    "description": "Get prices for all major crops"
                },
                "disease_list": {
                    "url": "GET /api/pest/diseases",
                    "description": "List all detectable diseases"
                }
            },
            "languages": ["hi (Hindi)", "en (English)"],
            "note": "Add ?language=en for English responses"
        }), 200
    
    # --- Health Check ---
    @app.route('/health')
    def health():
        return jsonify({"status": "healthy", "service": "smart-farming-api"}), 200
    
    # --- Error Handlers ---
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"status": "error", "error": "Endpoint not found"}), 404
    
    @app.errorhandler(413)
    def file_too_large(error):
        return jsonify({"status": "error", "error": "File too large. Max 16MB allowed."}), 413
    
    @app.errorhandler(500)
    def server_error(error):
        return jsonify({"status": "error", "error": "Internal server error"}), 500
    
    return app


# --- Run the application ---
if __name__ == '__main__':
    app = create_app()
    print("\n🚀 Server starting at http://localhost:5000")
    print("📋 API Docs at http://localhost:5000/")
    print("🛑 Press Ctrl+C to stop\n")
    app.run(host='0.0.0.0', port=5000, debug=True)
