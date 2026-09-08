"""
Market Price Service
Fetches agricultural commodity prices from government APIs
"""
import os
import json
import time
import requests
from datetime import datetime


class MarketService:
    """Agricultural market price service"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('MARKET_API_KEY', '')
        self.base_url = 'https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070'
        self.cache = {}
        self.cache_duration = 60 * 60  # 1 hour cache
    
    def get_prices(self, crop, state='Maharashtra', language='hi'):
        """
        Get latest mandi prices for a crop
        
        Args:
            crop: crop name (e.g., 'Onion', 'Tomato', 'Wheat')
            state: Indian state name
            language: 'hi' or 'en'
        
        Returns:
            dict with market price data
        """
        cache_key = f"price_{crop}_{state}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        # Use demo data if no API key
        if not self.api_key or self.api_key.startswith('your_'):
            return self._get_demo_prices(crop, state, language)
        
        try:
            params = {
                'api-key': self.api_key,
                'format': 'json',
                'filters[commodity]': crop,
                'filters[state]': state,
                'limit': 10,
                'sort[arrival_date]': 'desc'
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            prices = []
            for record in data.get("records", []):
                prices.append({
                    "market": record.get("market", "Unknown"),
                    "district": record.get("district", "Unknown"),
                    "min_price": float(record.get("min_price", 0)),
                    "max_price": float(record.get("max_price", 0)),
                    "modal_price": float(record.get("modal_price", 0)),
                    "arrival_date": record.get("arrival_date", "N/A"),
                    "variety": record.get("variety", "Other")
                })
            
            # Find best price
            best_price = max(prices, key=lambda x: x["modal_price"]) if prices else None
            
            result = {
                "status": "success",
                "crop": crop,
                "state": state,
                "prices": prices,
                "best_market": best_price,
                "total_records": len(prices),
                "fetched_at": datetime.now().isoformat()
            }
            
            self._set_cache(cache_key, result)
            return result
        
        except requests.exceptions.Timeout:
            return {"status": "error", "error": "Market API timeout"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def get_all_crops_prices(self, state='Maharashtra', language='hi'):
        """Get prices for major crops in a state"""
        major_crops = ['Onion', 'Tomato', 'Potato', 'Wheat', 'Rice', 'Soyabean', 
                       'Cotton', 'Maize', 'Gram', 'Groundnut']
        
        all_prices = {}
        for crop in major_crops:
            all_prices[crop] = self._get_demo_prices(crop, state, language)
        
        return {
            "status": "success",
            "state": state,
            "crops": all_prices,
            "updated_at": datetime.now().isoformat()
        }
    
    def _get_demo_prices(self, crop, state, language='hi'):
        """Demo price data for hackathon demos"""
        import random
        
        # Realistic price ranges for common Indian crops (₹ per quintal)
        price_ranges = {
            'Onion': (800, 2500),
            'Tomato': (500, 3000),
            'Potato': (400, 1200),
            'Wheat': (1800, 2400),
            'Rice': (1500, 3000),
            'Soyabean': (3500, 5500),
            'Cotton': (5000, 7000),
            'Maize': (1200, 2000),
            'Gram': (4000, 5500),
            'Groundnut': (4000, 6000),
            'Sugarcane': (2800, 3500),
            'Banana': (800, 2000),
            'Mango': (2000, 5000),
            'Grapes': (3000, 8000),
        }
        
        min_p, max_p = price_ranges.get(crop, (1000, 3000))
        
        # Mandi names in Maharashtra
        mandis = [
            {"name": "नासिक (Nashik)", "district": "Nashik"},
            {"name": "पुणे (Pune)", "district": "Pune"},
            {"name": "मुंबई (Mumbai)", "district": "Mumbai"},
            {"name": "नागपुर (Nagpur)", "district": "Nagpur"},
            {"name": "औरंगाबाद (Aurangabad)", "district": "Aurangabad"},
            {"name": "सोलापुर (Solapur)", "district": "Solapur"},
        ]
        
        prices = []
        for mandi in random.sample(mandis, min(4, len(mandis))):
            modal = random.randint(min_p, max_p)
            prices.append({
                "market": mandi["name"],
                "district": mandi["district"],
                "min_price": modal - random.randint(100, 300),
                "max_price": modal + random.randint(100, 400),
                "modal_price": modal,
                "arrival_date": datetime.now().strftime("%Y-%m-%d"),
                "variety": "Other"
            })
        
        # Sort by modal price descending
        prices.sort(key=lambda x: x["modal_price"], reverse=True)
        best = prices[0] if prices else None
        
        crop_names_hi = {
            'Onion': 'प्याज', 'Tomato': 'टमाटर', 'Potato': 'आलू',
            'Wheat': 'गेहूं', 'Rice': 'चावल', 'Soyabean': 'सोयाबीन',
            'Cotton': 'कपास', 'Maize': 'मक्का', 'Gram': 'चना',
            'Groundnut': 'मूंगफली', 'Sugarcane': 'गन्ना', 'Banana': 'केला',
            'Mango': 'आम', 'Grapes': 'अंगूर'
        }
        
        return {
            "status": "success",
            "crop": crop,
            "crop_hi": crop_names_hi.get(crop, crop),
            "state": state,
            "prices": prices,
            "best_market": best,
            "total_records": len(prices),
            "unit": "₹/quintal",
            "demo_mode": True,
            "fetched_at": datetime.now().isoformat()
        }
    
    def _get_cached(self, key):
        """Get data from cache"""
        if key in self.cache:
            data, timestamp = self.cache[key]
            if time.time() - timestamp < self.cache_duration:
                data["cached"] = True
                return data
        return None
    
    def _set_cache(self, key, data):
        """Store data in cache"""
        self.cache[key] = (data, time.time())
