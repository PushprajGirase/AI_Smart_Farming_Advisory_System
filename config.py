"""
Configuration settings for Smart Farming Advisory System
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'smart-farming-secret-key-2024')
    
    # Database
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'database', 'farming.db')
    
    # API Keys
    WEATHER_API_KEY = os.getenv('WEATHER_API_KEY', 'your_openweathermap_api_key')
    MARKET_API_KEY = os.getenv('MARKET_API_KEY', 'your_data_gov_api_key')
    
    # Model paths
    CROP_MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'crop_model.pkl')
    CROP_SCALER_PATH = os.path.join(os.path.dirname(__file__), 'models', 'scaler.pkl')
    PEST_MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'pest_model.h5')
    
    # Upload settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
    
    # External API URLs
    WEATHER_API_URL = 'http://api.openweathermap.org/data/2.5'
    MARKET_API_URL = 'https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070'


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
