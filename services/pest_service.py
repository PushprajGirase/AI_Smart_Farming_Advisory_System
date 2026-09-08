"""
Pest Detection Service
Uses MobileNetV2 transfer learning for plant disease detection
Falls back to a demo mode if model file is not available
"""
import os
import numpy as np
from utils.helpers import get_treatment


class PestDetector:
    """Plant disease detection using CNN (MobileNetV2)"""
    
    def __init__(self, model_path=None):
        self.model = None
        self.model_path = model_path or os.path.join('models', 'pest_model.h5')
        self.img_size = (224, 224)
        self.class_names = []
        self.demo_mode = False
        self._load_model()
    
    def _load_model(self):
        """Load the trained pest detection model"""
        if os.path.exists(self.model_path):
            try:
                from tensorflow.keras.models import load_model
                self.model = load_model(self.model_path)
                # Load class names if available
                class_file = os.path.join('models', 'pest_classes.txt')
                if os.path.exists(class_file):
                    with open(class_file, 'r') as f:
                        self.class_names = [line.strip() for line in f.readlines()]
                print("✅ Pest detection model loaded!")
            except Exception as e:
                print(f"⚠️ Could not load pest model: {e}")
                self._setup_demo_mode()
        else:
            self._setup_demo_mode()
    
    def _setup_demo_mode(self):
        """Setup demo mode with simulated predictions"""
        self.demo_mode = True
        self.class_names = [
            "Apple___Apple_scab",
            "Apple___Black_rot",
            "Apple___healthy",
            "Corn___Common_rust",
            "Corn___healthy",
            "Grape___Black_rot",
            "Grape___healthy",
            "Potato___Early_blight",
            "Potato___Late_blight",
            "Potato___healthy",
            "Tomato___Bacterial_spot",
            "Tomato___Early_blight",
            "Tomato___Late_blight",
            "Tomato___healthy",
        ]
        print("ℹ️ Pest detection running in DEMO mode (no trained model found)")
        print("   To use real model, train it with: python train_pest_model.py")
    
    def predict(self, image_path, language='hi'):
        """
        Predict plant disease from image
        
        Args:
            image_path: path to the uploaded leaf image
            language: 'hi' for Hindi, 'en' for English
        
        Returns:
            dict with disease name, confidence, and treatment
        """
        try:
            if self.demo_mode:
                return self._demo_predict(image_path, language)
            
            # Real prediction with trained model
            from tensorflow.keras.preprocessing import image
            
            img = image.load_img(image_path, target_size=self.img_size)
            img_array = image.img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0) / 255.0
            
            predictions = self.model.predict(img_array)
            class_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][class_idx]) * 100
            
            disease_key = self.class_names[class_idx] if class_idx < len(self.class_names) else "Unknown"
            treatment_info = get_treatment(disease_key, language)
            
            return {
                "status": "success",
                "disease": treatment_info["disease"],
                "disease_key": disease_key,
                "confidence": round(confidence, 1),
                "treatment": treatment_info["treatment"],
                "is_healthy": "healthy" in disease_key.lower()
            }
        
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _demo_predict(self, image_path, language='hi'):
        """Demo prediction using image analysis heuristics"""
        try:
            from PIL import Image
            
            # Analyze the image to generate a reasonable demo response
            img = Image.open(image_path)
            img_array = np.array(img.resize((64, 64)))
            
            # Use image color statistics to pick a "prediction"
            avg_green = np.mean(img_array[:, :, 1]) if len(img_array.shape) == 3 else 128
            avg_red = np.mean(img_array[:, :, 0]) if len(img_array.shape) == 3 else 128
            
            # Simple heuristic: high green = healthy, high red/brown = diseased
            green_ratio = avg_green / (avg_red + 1)
            
            if green_ratio > 1.2:
                # Mostly green - likely healthy
                disease_options = [c for c in self.class_names if "healthy" in c.lower()]
                confidence = 85.0 + np.random.uniform(0, 10)
            else:
                # Not very green - possibly diseased
                disease_options = [c for c in self.class_names if "healthy" not in c.lower()]
                confidence = 70.0 + np.random.uniform(0, 20)
            
            # Pick one from options
            disease_key = disease_options[hash(image_path) % len(disease_options)] if disease_options else self.class_names[0]
            treatment_info = get_treatment(disease_key, language)
            
            return {
                "status": "success",
                "disease": treatment_info["disease"],
                "disease_key": disease_key,
                "confidence": round(confidence, 1),
                "treatment": treatment_info["treatment"],
                "is_healthy": "healthy" in disease_key.lower(),
                "demo_mode": True,
                "note": "Demo mode - train the model for real predictions"
            }
        
        except Exception as e:
            return {
                "status": "error",
                "error": f"Demo prediction failed: {str(e)}"
            }
