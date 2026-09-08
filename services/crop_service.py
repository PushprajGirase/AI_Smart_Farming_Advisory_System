"""
Crop Recommendation Service
Uses a trained Random Forest model to recommend crops based on soil parameters
"""
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from utils.helpers import get_crop_info


class CropRecommender:
    """Crop recommendation using Random Forest classifier"""
    
    def __init__(self, model_path=None, scaler_path=None):
        self.model = None
        self.scaler = None
        self.model_path = model_path or os.path.join('models', 'crop_model.pkl')
        self.scaler_path = scaler_path or os.path.join('models', 'scaler.pkl')
        self.feature_names = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
        self._load_or_train()
    
    def _load_or_train(self):
        """Load existing model or train a new one with sample data"""
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            try:
                self.model = joblib.load(self.model_path)
                self.scaler = joblib.load(self.scaler_path)
                print("✅ Crop model loaded from disk")
                return
            except Exception as e:
                print(f"⚠️ Failed to load model: {e}")
        
        print("🔄 Training new crop recommendation model with sample data...")
        self._train_with_sample_data()
    
    def _train_with_sample_data(self):
        """Train model with embedded sample data (no external CSV needed)"""
        # Sample data representing Indian crops and their growing conditions
        # Format: N, P, K, temperature, humidity, ph, rainfall, label
        sample_data = [
            # Rice - high N, moderate P, moderate K, warm, humid, slightly acidic, high rainfall
            [80, 48, 40, 24, 82, 6.5, 230, "rice"],
            [85, 42, 38, 25, 80, 6.8, 220, "rice"],
            [90, 45, 42, 23, 85, 6.2, 240, "rice"],
            [78, 50, 35, 26, 78, 6.7, 210, "rice"],
            [82, 46, 44, 22, 88, 6.4, 250, "rice"],
            [88, 40, 36, 25, 83, 6.6, 235, "rice"],
            [75, 52, 41, 24, 86, 6.3, 225, "rice"],
            [92, 44, 39, 23, 81, 6.9, 215, "rice"],
            
            # Wheat - moderate N, high P, moderate K, cool, moderate humidity, neutral pH, low rainfall
            [40, 68, 40, 18, 60, 7.0, 80, "wheat"],
            [35, 72, 38, 20, 55, 7.2, 75, "wheat"],
            [42, 65, 42, 17, 62, 6.8, 85, "wheat"],
            [38, 70, 36, 19, 58, 7.1, 70, "wheat"],
            [45, 66, 44, 16, 64, 6.9, 90, "wheat"],
            [37, 74, 40, 21, 56, 7.3, 78, "wheat"],
            [43, 67, 37, 18, 61, 7.0, 82, "wheat"],
            [36, 71, 43, 19, 57, 7.2, 72, "wheat"],
            
            # Maize - high N, moderate P/K, warm, moderate humidity
            [70, 45, 25, 22, 65, 6.5, 90, "maize"],
            [75, 42, 28, 24, 62, 6.8, 85, "maize"],
            [68, 48, 22, 21, 68, 6.2, 95, "maize"],
            [72, 44, 26, 23, 64, 6.6, 88, "maize"],
            [78, 40, 30, 25, 60, 6.9, 82, "maize"],
            [65, 50, 24, 20, 70, 6.3, 92, "maize"],
            [74, 43, 27, 22, 66, 6.7, 87, "maize"],
            [69, 47, 23, 23, 63, 6.4, 90, "maize"],
            
            # Cotton - moderate N, low P, high K, hot, dry
            [50, 25, 60, 28, 50, 7.0, 60, "cotton"],
            [55, 22, 65, 30, 48, 7.2, 55, "cotton"],
            [48, 28, 58, 27, 52, 6.8, 65, "cotton"],
            [52, 24, 62, 29, 46, 7.1, 58, "cotton"],
            [58, 20, 68, 31, 44, 7.3, 52, "cotton"],
            [46, 30, 56, 26, 54, 6.9, 68, "cotton"],
            [54, 23, 64, 28, 49, 7.0, 60, "cotton"],
            [51, 26, 59, 30, 47, 7.2, 56, "cotton"],
            
            # Chickpea - low N, moderate P, low K, cool, dry, alkaline
            [18, 65, 18, 18, 35, 7.5, 45, "chickpea"],
            [20, 62, 20, 17, 38, 7.8, 40, "chickpea"],
            [15, 68, 16, 19, 32, 7.2, 50, "chickpea"],
            [22, 60, 22, 16, 40, 7.6, 42, "chickpea"],
            [17, 66, 17, 20, 34, 7.4, 48, "chickpea"],
            [21, 63, 19, 18, 36, 7.7, 44, "chickpea"],
            [16, 67, 15, 17, 33, 7.3, 46, "chickpea"],
            [19, 64, 21, 19, 37, 7.5, 43, "chickpea"],
            
            # Banana - high N/K, warm, very humid, acidic, high rainfall
            [100, 75, 50, 28, 80, 5.8, 110, "banana"],
            [105, 72, 55, 27, 82, 6.0, 105, "banana"],
            [95, 78, 48, 29, 78, 5.6, 115, "banana"],
            [102, 74, 52, 26, 84, 5.9, 108, "banana"],
            [108, 70, 58, 30, 76, 6.2, 100, "banana"],
            [98, 76, 46, 28, 86, 5.7, 118, "banana"],
            [104, 73, 54, 27, 81, 6.1, 106, "banana"],
            [96, 77, 49, 29, 79, 5.8, 112, "banana"],
            
            # Mango - moderate N, low P, high K, hot, moderate humidity
            [20, 18, 30, 32, 55, 6.0, 100, "mango"],
            [25, 15, 35, 34, 52, 6.3, 95, "mango"],
            [18, 20, 28, 30, 58, 5.8, 105, "mango"],
            [22, 17, 32, 33, 54, 6.1, 98, "mango"],
            [28, 14, 38, 35, 50, 6.4, 90, "mango"],
            [16, 22, 26, 31, 60, 5.9, 108, "mango"],
            [24, 16, 34, 32, 56, 6.2, 96, "mango"],
            [21, 19, 31, 34, 53, 6.0, 102, "mango"],
            
            # Grapes - low N, high P/K, moderate temp, low humidity
            [25, 120, 200, 24, 40, 6.0, 50, "grapes"],
            [28, 115, 210, 22, 42, 6.2, 48, "grapes"],
            [22, 125, 195, 25, 38, 5.8, 52, "grapes"],
            [26, 118, 205, 23, 44, 6.1, 46, "grapes"],
            [30, 112, 215, 21, 36, 6.3, 45, "grapes"],
            [20, 128, 190, 26, 46, 5.9, 55, "grapes"],
            [27, 116, 208, 24, 41, 6.0, 49, "grapes"],
            [24, 122, 198, 23, 43, 6.2, 51, "grapes"],
            
            # Lentil - very low N, high P, moderate K, cool, dry
            [12, 60, 20, 20, 45, 7.0, 50, "lentil"],
            [15, 58, 22, 18, 48, 7.2, 45, "lentil"],
            [10, 62, 18, 21, 42, 6.8, 55, "lentil"],
            [14, 56, 24, 19, 50, 7.1, 48, "lentil"],
            [16, 64, 16, 17, 40, 7.3, 42, "lentil"],
            [11, 61, 19, 22, 46, 6.9, 52, "lentil"],
            [13, 59, 21, 20, 44, 7.0, 50, "lentil"],
            [15, 57, 23, 18, 47, 7.2, 46, "lentil"],
            
            # Coconut - moderate N, low P, high K, tropical, very humid
            [22, 12, 32, 30, 90, 5.5, 150, "coconut"],
            [25, 10, 35, 28, 92, 5.8, 145, "coconut"],
            [20, 14, 30, 31, 88, 5.3, 155, "coconut"],
            [24, 11, 34, 29, 94, 5.6, 148, "coconut"],
            [28, 8, 38, 32, 86, 6.0, 140, "coconut"],
            [18, 16, 28, 27, 96, 5.4, 158, "coconut"],
            [23, 13, 33, 30, 91, 5.7, 150, "coconut"],
            [21, 15, 31, 29, 93, 5.5, 152, "coconut"],
            
            # Orange - moderate N/P/K, warm, moderate humidity
            [15, 18, 10, 26, 65, 6.5, 110, "orange"],
            [18, 16, 12, 28, 62, 6.8, 105, "orange"],
            [12, 20, 8, 24, 68, 6.2, 115, "orange"],
            [16, 17, 11, 27, 64, 6.6, 108, "orange"],
            [20, 14, 14, 29, 60, 6.9, 100, "orange"],
            [14, 22, 9, 25, 70, 6.3, 118, "orange"],
            [17, 19, 13, 26, 66, 6.7, 112, "orange"],
            [13, 21, 7, 28, 63, 6.4, 106, "orange"],
            
            # Jute - high N, low P/K, hot, very humid, high rainfall
            [60, 35, 40, 28, 85, 6.5, 175, "jute"],
            [65, 32, 38, 30, 82, 6.8, 170, "jute"],
            [58, 38, 42, 27, 88, 6.2, 180, "jute"],
            [62, 34, 36, 29, 84, 6.6, 172, "jute"],
            [68, 30, 44, 31, 80, 6.9, 165, "jute"],
            [56, 40, 45, 26, 90, 6.3, 185, "jute"],
            [64, 33, 39, 28, 86, 6.7, 175, "jute"],
            [61, 36, 41, 30, 83, 6.4, 168, "jute"],
            
            # Coffee - moderate N, low P, high K, moderate temp, humid, acidic
            [40, 28, 48, 24, 75, 5.5, 160, "coffee"],
            [45, 25, 52, 22, 78, 5.8, 155, "coffee"],
            [38, 30, 46, 25, 72, 5.2, 165, "coffee"],
            [42, 27, 50, 23, 76, 5.6, 158, "coffee"],
            [48, 22, 55, 21, 80, 5.9, 150, "coffee"],
            [36, 32, 44, 26, 70, 5.3, 168, "coffee"],
            [44, 26, 51, 24, 77, 5.7, 160, "coffee"],
            [41, 29, 47, 23, 74, 5.4, 162, "coffee"],
        ]
        
        # Convert to DataFrame
        columns = self.feature_names + ['label']
        df = pd.DataFrame(sample_data, columns=columns)
        
        X = df[self.feature_names].values
        y = df['label'].values
        
        # Scale features
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Random Forest
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )
        self.model.fit(X_scaled, y)
        
        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(self.model, self.model_path)
        joblib.dump(self.scaler, self.scaler_path)
        print(f"✅ Crop model trained and saved! Classes: {list(self.model.classes_)}")
    
    def predict(self, soil_data, top_n=3, language='hi'):
        """
        Predict top N crops for given soil conditions
        
        Args:
            soil_data: dict with keys N, P, K, temperature, humidity, ph, rainfall
            top_n: number of top recommendations (default 3)
            language: 'hi' for Hindi, 'en' for English
        
        Returns:
            list of top crop recommendations with confidence and info
        """
        try:
            # Validate and extract features
            features = []
            for feat in self.feature_names:
                if feat not in soil_data:
                    return {"error": f"Missing field: {feat}"}
                features.append(float(soil_data[feat]))
            
            # Scale and predict
            features_arr = np.array([features])
            features_scaled = self.scaler.transform(features_arr)
            probabilities = self.model.predict_proba(features_scaled)[0]
            
            # Get top N predictions
            top_indices = probabilities.argsort()[-top_n:][::-1]
            
            recommendations = []
            for idx in top_indices:
                crop_name = self.model.classes_[idx]
                confidence = round(float(probabilities[idx]) * 100, 1)
                crop_info = get_crop_info(crop_name, language)
                
                recommendations.append({
                    "crop": crop_name,
                    "crop_local": crop_info["name_local"],
                    "emoji": crop_info["emoji"],
                    "confidence": confidence,
                    "season": crop_info["season"],
                    "water_need": crop_info["water_need"]
                })
            
            return {"recommendations": recommendations, "status": "success"}
        
        except Exception as e:
            return {"error": str(e), "status": "error"}
