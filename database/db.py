"""
Database initialization and connection management
Uses SQLite for hackathon simplicity — easily swappable to PostgreSQL
"""
import sqlite3
import os
import hashlib
import secrets
from datetime import datetime


def get_db_path():
    """Get the database file path"""
    db_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(db_dir, 'farming.db')


def get_connection():
    """Get a database connection with row factory"""
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password, salt=None):
    """Hash a password with salt"""
    if salt is None:
        salt = secrets.token_hex(16)
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}:{hashed}"


def verify_password(stored_hash, password):
    """Verify a password against stored hash"""
    try:
        salt, hashed = stored_hash.split(':')
        check = hashlib.sha256((salt + password).encode()).hexdigest()
        return check == hashed
    except Exception:
        return False


def init_db():
    """Initialize the database with schema"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # ---- Users Table ----
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            email TEXT DEFAULT '',
            password_hash TEXT NOT NULL,
            location TEXT DEFAULT '',
            state TEXT DEFAULT 'Maharashtra',
            language TEXT DEFAULT 'hi',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # ---- Farmers Table (legacy, kept for compatibility) ----
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS farmers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            location TEXT DEFAULT '',
            state TEXT DEFAULT '',
            language TEXT DEFAULT 'hi',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # ---- Crop Queries / Report History ----
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS crop_queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            nitrogen REAL,
            phosphorus REAL,
            potassium REAL,
            temperature REAL,
            humidity REAL,
            ph REAL,
            rainfall REAL,
            recommended_crop TEXT,
            all_recommendations TEXT,
            confidence REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # ---- Pest Detections Table ----
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pest_detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            image_path TEXT,
            detected_disease TEXT,
            confidence REAL,
            treatment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # ---- Weather Cache Table ----
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weather_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT NOT NULL,
            data TEXT NOT NULL,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # ---- Market Price Cache Table ----
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS market_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop TEXT NOT NULL,
            state TEXT DEFAULT 'Maharashtra',
            data TEXT NOT NULL,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print("  Database initialized successfully!")


# ---- User CRUD Operations ----

def create_user(name, phone, password, email='', location='', state='Maharashtra'):
    """Create a new user account"""
    conn = get_connection()
    try:
        password_hash = hash_password(password)
        conn.execute(
            'INSERT INTO users (name, phone, email, password_hash, location, state) VALUES (?, ?, ?, ?, ?, ?)',
            (name, phone, email, password_hash, location, state)
        )
        conn.commit()
        user = conn.execute('SELECT * FROM users WHERE phone = ?', (phone,)).fetchone()
        return dict(user) if user else None
    except sqlite3.IntegrityError:
        return None  # Phone already exists
    finally:
        conn.close()


def authenticate_user(phone, password):
    """Authenticate user by phone and password"""
    conn = get_connection()
    try:
        user = conn.execute('SELECT * FROM users WHERE phone = ?', (phone,)).fetchone()
        if user and verify_password(user['password_hash'], password):
            return dict(user)
        return None
    finally:
        conn.close()


def get_user_by_id(user_id):
    """Get user by ID"""
    conn = get_connection()
    try:
        user = conn.execute('SELECT id, name, phone, email, location, state, language, created_at FROM users WHERE id = ?', (user_id,)).fetchone()
        return dict(user) if user else None
    finally:
        conn.close()


def save_crop_query(user_id, soil_data, recommendations):
    """Save crop recommendation query for report generation"""
    import json
    conn = get_connection()
    try:
        top_crop = recommendations[0] if recommendations else {}
        conn.execute('''
            INSERT INTO crop_queries 
            (user_id, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall, recommended_crop, all_recommendations, confidence)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            soil_data.get('N', 0),
            soil_data.get('P', 0),
            soil_data.get('K', 0),
            soil_data.get('temperature', 0),
            soil_data.get('humidity', 0),
            soil_data.get('ph', 0),
            soil_data.get('rainfall', 0),
            top_crop.get('crop', ''),
            json.dumps(recommendations),
            top_crop.get('confidence', 0)
        ))
        conn.commit()
    finally:
        conn.close()


def get_user_crop_history(user_id, limit=20):
    """Get user's crop query history for reports"""
    import json
    conn = get_connection()
    try:
        rows = conn.execute(
            'SELECT * FROM crop_queries WHERE user_id = ? ORDER BY created_at DESC LIMIT ?',
            (user_id, limit)
        ).fetchall()
        results = []
        for row in rows:
            r = dict(row)
            try:
                r['all_recommendations'] = json.loads(r['all_recommendations']) if r['all_recommendations'] else []
            except json.JSONDecodeError:
                r['all_recommendations'] = []
            results.append(r)
        return results
    finally:
        conn.close()


if __name__ == '__main__':
    init_db()
