"""
Pest Detection API Routes
"""
import os
import uuid
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

pest_bp = Blueprint('pest', __name__)

# Service will be injected from app.py
pest_service = None
upload_folder = 'uploads'


def init_pest_routes(service, upload_dir='uploads'):
    """Initialize with pest service instance"""
    global pest_service, upload_folder
    pest_service = service
    upload_folder = upload_dir
    os.makedirs(upload_folder, exist_ok=True)


def allowed_file(filename):
    """Check if file extension is allowed"""
    allowed = {'png', 'jpg', 'jpeg', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed


@pest_bp.route('/detect', methods=['POST'])
def detect_pest():
    """
    POST /api/pest/detect
    
    Request: multipart/form-data with 'image' file
    Optional query params: language=hi (default) or language=en
    
    Returns: Disease detection result with treatment
    """
    try:
        # Check if image is in the request
        if 'image' not in request.files:
            return jsonify({
                "status": "error",
                "error": "कृपया एक फोटो अपलोड करें (No image uploaded)"
            }), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({
                "status": "error",
                "error": "कोई फ़ाइल नहीं चुनी गई (No file selected)"
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                "status": "error",
                "error": "केवल PNG, JPG, JPEG, WEBP फ़ाइलें अनुमत हैं (Only image files allowed)"
            }), 400
        
        # Save the uploaded file
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)
        
        # Get language preference
        language = request.form.get('language', request.args.get('language', 'hi'))
        
        # Run prediction
        result = pest_service.predict(filepath, language=language)
        
        if result.get("status") == "error":
            return jsonify(result), 500
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500


@pest_bp.route('/diseases', methods=['GET'])
def list_diseases():
    """GET /api/pest/diseases - List all detectable diseases"""
    from utils.helpers import TREATMENT_DATABASE
    
    language = request.args.get('language', 'hi')
    diseases = []
    for key, info in TREATMENT_DATABASE.items():
        diseases.append({
            "key": key,
            "name": info.get(f"disease_{language}", info.get("disease_en", key)),
            "treatment": info.get(f"treatment_{language}", info.get("treatment_en", ""))
        })
    
    return jsonify({"status": "success", "diseases": diseases, "count": len(diseases)}), 200
