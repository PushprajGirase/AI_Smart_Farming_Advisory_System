"""
Authentication API Routes
Login, Register, Profile, and Report endpoints
"""
import json
from flask import Blueprint, request, jsonify, session
from database.db import create_user, authenticate_user, get_user_by_id, save_crop_query, get_user_crop_history

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    POST /api/auth/register
    Body: { "name": "...", "phone": "...", "password": "...", "email": "...", "location": "...", "state": "..." }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "error": "No data provided"}), 400
        
        name = data.get('name', '').strip()
        phone = data.get('phone', '').strip()
        password = data.get('password', '').strip()
        email = data.get('email', '').strip()
        location = data.get('location', '').strip()
        state = data.get('state', 'Maharashtra').strip()
        
        if not name or not phone or not password:
            return jsonify({"status": "error", "error": "Name, phone and password are required"}), 400
        
        if len(phone) < 10:
            return jsonify({"status": "error", "error": "Invalid phone number"}), 400
        
        if len(password) < 4:
            return jsonify({"status": "error", "error": "Password must be at least 4 characters"}), 400
        
        user = create_user(name, phone, password, email, location, state)
        
        if user is None:
            return jsonify({"status": "error", "error": "Phone number already registered"}), 409
        
        # Set session
        session['user_id'] = user['id']
        
        return jsonify({
            "status": "success",
            "message": "Account created successfully!",
            "user": {
                "id": user['id'],
                "name": user['name'],
                "phone": user['phone'],
                "email": user.get('email', ''),
                "location": user.get('location', ''),
                "state": user.get('state', '')
            }
        }), 201
    
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    POST /api/auth/login
    Body: { "phone": "...", "password": "..." }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "error": "No data provided"}), 400
        
        phone = data.get('phone', '').strip()
        password = data.get('password', '').strip()
        
        if not phone or not password:
            return jsonify({"status": "error", "error": "Phone and password are required"}), 400
        
        user = authenticate_user(phone, password)
        
        if user is None:
            return jsonify({"status": "error", "error": "Invalid phone number or password"}), 401
        
        # Set session
        session['user_id'] = user['id']
        
        return jsonify({
            "status": "success",
            "message": "Login successful!",
            "user": {
                "id": user['id'],
                "name": user['name'],
                "phone": user['phone'],
                "email": user.get('email', ''),
                "location": user.get('location', ''),
                "state": user.get('state', '')
            }
        }), 200
    
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """POST /api/auth/logout"""
    session.pop('user_id', None)
    return jsonify({"status": "success", "message": "Logged out"}), 200


@auth_bp.route('/me', methods=['GET'])
def get_profile():
    """GET /api/auth/me - Get current logged in user"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"status": "error", "error": "Not logged in"}), 401
    
    user = get_user_by_id(user_id)
    if not user:
        session.pop('user_id', None)
        return jsonify({"status": "error", "error": "User not found"}), 404
    
    return jsonify({"status": "success", "user": user}), 200


@auth_bp.route('/save-crop', methods=['POST'])
def save_crop():
    """POST /api/auth/save-crop - Save a crop query result"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"status": "error", "error": "Login required"}), 401
    
    try:
        data = request.get_json()
        soil_data = data.get('soil_data', {})
        recommendations = data.get('recommendations', [])
        
        save_crop_query(user_id, soil_data, recommendations)
        
        return jsonify({"status": "success", "message": "Crop query saved!"}), 200
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500


@auth_bp.route('/report', methods=['GET'])
def get_report():
    """GET /api/auth/report - Get crop history for report download"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"status": "error", "error": "Login required"}), 401
    
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({"status": "error", "error": "User not found"}), 404
    
    history = get_user_crop_history(user_id, limit=50)
    
    return jsonify({
        "status": "success",
        "user": user,
        "history": history,
        "total_queries": len(history)
    }), 200
