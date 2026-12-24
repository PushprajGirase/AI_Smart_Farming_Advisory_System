"""
Utility helper functions for the Smart Farming Advisory System
"""
import os
import json
from datetime import datetime, timedelta


# ---- Treatment Database (Hindi + English) ----
TREATMENT_DATABASE = {
    "Apple___Apple_scab": {
        "disease_hi": "सेब का पपड़ी रोग",
        "disease_en": "Apple Scab",
        "treatment_hi": "मैंकोज़ेब 75% WP @ 2.5 ग्राम/लीटर पानी में मिलाकर छिड़काव करें। संक्रमित पत्तियां हटाएं।",
        "treatment_en": "Spray Mancozeb 75% WP @ 2.5g/L water. Remove infected leaves."
    },
    "Apple___Black_rot": {
        "disease_hi": "सेब का काला सड़न रोग",
        "disease_en": "Apple Black Rot",
        "treatment_hi": "कैप्टान 50% WP @ 2.5 ग्राम/लीटर पानी में छिड़काव करें। मृत शाखाएं काटें।",
        "treatment_en": "Spray Captan 50% WP @ 2.5g/L water. Prune dead branches."
    },
    "Tomato___Late_blight": {
        "disease_hi": "टमाटर का पछेती झुलसा",
        "disease_en": "Tomato Late Blight",
        "treatment_hi": "मेटालैक्सिल + मैंकोज़ेब @ 2.5 ग्राम/लीटर पानी में छिड़काव करें। फसल चक्र अपनाएं।",
        "treatment_en": "Spray Metalaxyl + Mancozeb @ 2.5g/L water. Practice crop rotation."
    },
    "Tomato___Early_blight": {
        "disease_hi": "टमाटर का अगेती झुलसा",
        "disease_en": "Tomato Early Blight",
        "treatment_hi": "क्लोरोथालोनिल 75% WP @ 2 ग्राम/लीटर पानी में छिड़काव करें।",
        "treatment_en": "Spray Chlorothalonil 75% WP @ 2g/L water."
    },
    "Tomato___Bacterial_spot": {
        "disease_hi": "टमाटर का जीवाणु धब्बा रोग",
        "disease_en": "Tomato Bacterial Spot",
        "treatment_hi": "कॉपर ऑक्सीक्लोराइड @ 3 ग्राम/लीटर पानी में छिड़काव करें।",
        "treatment_en": "Spray Copper Oxychloride @ 3g/L water."
    },
    "Potato___Late_blight": {
        "disease_hi": "आलू का पछेती झुलसा",
        "disease_en": "Potato Late Blight",
        "treatment_hi": "मैंकोज़ेब 75% WP @ 2.5 ग्राम/लीटर पानी में 7 दिन के अंतराल पर छिड़काव करें।",
        "treatment_en": "Spray Mancozeb 75% WP @ 2.5g/L water at 7-day intervals."
    },
    "Potato___Early_blight": {
        "disease_hi": "आलू का अगेती झुलसा",
        "disease_en": "Potato Early Blight",
        "treatment_hi": "क्लोरोथालोनिल @ 2 ग्राम/लीटर या मैंकोज़ेब @ 2.5 ग्राम/लीटर छिड़काव करें।",
        "treatment_en": "Spray Chlorothalonil @ 2g/L or Mancozeb @ 2.5g/L water."
    },
    "Corn___Common_rust": {
        "disease_hi": "मक्का का सामान्य रतुआ",
        "disease_en": "Corn Common Rust",
        "treatment_hi": "मैंकोज़ेब 75% WP @ 2.5 ग्राम/लीटर पानी में छिड़काव करें। प्रतिरोधी किस्में लगाएं।",
        "treatment_en": "Spray Mancozeb @ 2.5g/L water. Plant resistant varieties."
    },
    "Grape___Black_rot": {
        "disease_hi": "अंगूर का काला सड़न",
        "disease_en": "Grape Black Rot",
        "treatment_hi": "मैंकोज़ेब @ 2.5 ग्राम/लीटर और कैप्टान @ 2 ग्राम/लीटर बारी-बारी छिड़काव करें।",
        "treatment_en": "Alternate sprays of Mancozeb @ 2.5g/L and Captan @ 2g/L water."
    },
    "healthy": {
        "disease_hi": "स्वस्थ पौधा ✅",
        "disease_en": "Healthy Plant ✅",
        "treatment_hi": "आपका पौधा स्वस्थ है! नियमित रूप से पानी और खाद दें।",
        "treatment_en": "Your plant is healthy! Continue regular watering and fertilizing."
    }
}

# ---- Crop Information Database ----
CROP_INFO = {
    "rice": {"hi": "चावल", "emoji": "🌾", "season": "खरीफ (Kharif)", "water": "High"},
    "wheat": {"hi": "गेहूं", "emoji": "🌾", "season": "रबी (Rabi)", "water": "Medium"},
    "maize": {"hi": "मक्का", "emoji": "🌽", "season": "खरीफ (Kharif)", "water": "Medium"},
    "chickpea": {"hi": "चना", "emoji": "🫘", "season": "रबी (Rabi)", "water": "Low"},
    "kidneybeans": {"hi": "राजमा", "emoji": "🫘", "season": "रबी (Rabi)", "water": "Medium"},
    "pigeonpeas": {"hi": "अरहर", "emoji": "🫘", "season": "खरीफ (Kharif)", "water": "Low"},
    "mothbeans": {"hi": "मोठ", "emoji": "🫘", "season": "खरीफ (Kharif)", "water": "Low"},
    "mungbean": {"hi": "मूंग", "emoji": "🫘", "season": "खरीफ (Kharif)", "water": "Low"},
    "blackgram": {"hi": "उड़द", "emoji": "🫘", "season": "खरीफ (Kharif)", "water": "Low"},
    "lentil": {"hi": "मसूर", "emoji": "🫘", "season": "रबी (Rabi)", "water": "Low"},
    "pomegranate": {"hi": "अनार", "emoji": "🍎", "season": "वार्षिक (Perennial)", "water": "Medium"},
    "banana": {"hi": "केला", "emoji": "🍌", "season": "वार्षिक (Perennial)", "water": "High"},
    "mango": {"hi": "आम", "emoji": "🥭", "season": "वार्षिक (Perennial)", "water": "Medium"},
    "grapes": {"hi": "अंगूर", "emoji": "🍇", "season": "वार्षिक (Perennial)", "water": "Medium"},
    "watermelon": {"hi": "तरबूज", "emoji": "🍉", "season": "ज़ायद (Zaid)", "water": "High"},
    "muskmelon": {"hi": "खरबूजा", "emoji": "🍈", "season": "ज़ायद (Zaid)", "water": "Medium"},
    "apple": {"hi": "सेब", "emoji": "🍎", "season": "वार्षिक (Perennial)", "water": "Medium"},
    "orange": {"hi": "संतरा", "emoji": "🍊", "season": "वार्षिक (Perennial)", "water": "Medium"},
    "papaya": {"hi": "पपीता", "emoji": "🍈", "season": "वार्षिक (Perennial)", "water": "Medium"},
    "coconut": {"hi": "नारियल", "emoji": "🥥", "season": "वार्षिक (Perennial)", "water": "High"},
    "cotton": {"hi": "कपास", "emoji": "🌿", "season": "खरीफ (Kharif)", "water": "Medium"},
    "jute": {"hi": "जूट", "emoji": "🌿", "season": "खरीफ (Kharif)", "water": "High"},
    "coffee": {"hi": "कॉफ़ी", "emoji": "☕", "season": "वार्षिक (Perennial)", "water": "High"},
}

# ---- Weather-based Farming Tips ----
WEATHER_TIPS = {
    "heavy_rain": {
        "hi": "⚠️ भारी बारिश की चेतावनी! सिंचाई बंद करें। खेत में जल निकासी की व्यवस्था करें।",
        "en": "⚠️ Heavy rain warning! Stop irrigation. Ensure proper field drainage."
    },
    "high_temp": {
        "hi": "🌡️ तापमान अधिक है! सुबह या शाम को ही खेत में काम करें। फसल को मल्चिंग से बचाएं।",
        "en": "🌡️ High temperature! Work in fields only morning/evening. Use mulching to protect crops."
    },
    "low_temp": {
        "hi": "❄️ ठंड की चेतावनी! फसल को ढकने की व्यवस्था करें। सिंचाई रात में न करें।",
        "en": "❄️ Cold warning! Cover crops if possible. Avoid night irrigation."
    },
    "good_weather": {
        "hi": "✅ मौसम अच्छा है! खाद और कीटनाशक छिड़काव के लिए उपयुक्त समय।",
        "en": "✅ Good weather! Suitable time for fertilizer and pesticide spraying."
    },
    "windy": {
        "hi": "💨 तेज हवा! कीटनाशक छिड़काव न करें। पौधों को सहारा दें।",
        "en": "💨 Strong winds! Avoid pesticide spraying. Provide support to plants."
    },
    "humid": {
        "hi": "💧 नमी अधिक है! फफूंद रोगों का खतरा। फफूंदनाशक छिड़काव करें।",
        "en": "💧 High humidity! Risk of fungal diseases. Apply fungicide spray."
    }
}


def get_treatment(disease_key, language='hi'):
    """Get treatment info for a detected disease"""
    # Try exact match first
    if disease_key in TREATMENT_DATABASE:
        info = TREATMENT_DATABASE[disease_key]
        return {
            "disease": info.get(f"disease_{language}", info.get("disease_en", disease_key)),
            "treatment": info.get(f"treatment_{language}", info.get("treatment_en", "Consult local agriculture officer."))
        }
    
    # Try partial match
    for key, info in TREATMENT_DATABASE.items():
        if key.lower() in disease_key.lower() or disease_key.lower() in key.lower():
            return {
                "disease": info.get(f"disease_{language}", info.get("disease_en", disease_key)),
                "treatment": info.get(f"treatment_{language}", info.get("treatment_en", "Consult local agriculture officer."))
            }
    
    # Check if healthy
    if "healthy" in disease_key.lower():
        info = TREATMENT_DATABASE["healthy"]
        return {
            "disease": info[f"disease_{language}"],
            "treatment": info[f"treatment_{language}"]
        }
    
    # Default response
    return {
        "disease": disease_key.replace("_", " "),
        "treatment": "कृपया अपने स्थानीय कृषि अधिकारी से संपर्क करें।" if language == 'hi' 
                     else "Please consult your local agriculture officer."
    }


def get_crop_info(crop_name, language='hi'):
    """Get crop information in the specified language"""
    crop_key = crop_name.lower().strip()
    if crop_key in CROP_INFO:
        info = CROP_INFO[crop_key]
        return {
            "name_local": info.get('hi', crop_name),
            "emoji": info.get('emoji', '🌱'),
            "season": info.get('season', 'Unknown'),
            "water_need": info.get('water', 'Medium')
        }
    return {
        "name_local": crop_name,
        "emoji": "🌱",
        "season": "Unknown",
        "water_need": "Medium"
    }


def get_weather_tip(temp, humidity, wind_speed, rain=0, language='hi'):
    """Generate farming tips based on weather conditions"""
    # Fall back to Hindi for unsupported languages (mr, te, kn, etc.)
    lang = language if language in ('hi', 'en') else 'hi'
    tips = []
    
    if rain > 50:
        tips.append(WEATHER_TIPS["heavy_rain"][lang])
    if temp > 40:
        tips.append(WEATHER_TIPS["high_temp"][lang])
    elif temp < 5:
        tips.append(WEATHER_TIPS["low_temp"][lang])
    if wind_speed > 30:
        tips.append(WEATHER_TIPS["windy"][lang])
    if humidity > 85:
        tips.append(WEATHER_TIPS["humid"][lang])
    
    if not tips:
        tips.append(WEATHER_TIPS["good_weather"][lang])
    
    return tips


def is_cache_valid(fetched_at_str, max_age_minutes=30):
    """Check if cached data is still valid"""
    try:
        fetched_at = datetime.fromisoformat(fetched_at_str)
        return datetime.now() - fetched_at < timedelta(minutes=max_age_minutes)
    except (ValueError, TypeError):
        return False


def allowed_file(filename, allowed_extensions=None):
    """Check if uploaded file has an allowed extension"""
    if allowed_extensions is None:
        allowed_extensions = {'png', 'jpg', 'jpeg', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions
