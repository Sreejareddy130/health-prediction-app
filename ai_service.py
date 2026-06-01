import requests
import os
from dotenv import load_dotenv

load_dotenv()

class HealthAIPrediction:
    """Handles AI/ML predictions for health data"""
    
    def __init__(self):
        # Using Hugging Face API
        self.hf_api_key = os.getenv('HUGGINGFACE_API_KEY', '')
        self.hf_endpoint = "https://api-inference.huggingface.co/models/gpt2"
        
        # Alternative: Using custom logic with thresholds
        self.use_custom_model = True
    
    def predict_health_condition_custom(self, glucose, haemoglobin, cholesterol, age):
        """
        Custom ML model using medical thresholds
        This is based on standard medical guidelines
        """
        remarks = []
        risk_score = 0
        
        # Glucose Analysis
        if glucose < 70:
            remarks.append("⚠️ Low blood glucose (Hypoglycemia)")
            risk_score += 2
        elif glucose > 126:
            remarks.append("⚠️ Elevated glucose levels (Prediabetes/Diabetes risk)")
            risk_score += 3
        else:
            remarks.append("✓ Normal glucose level")
        
        # Haemoglobin Analysis
        if haemoglobin < 7:
            remarks.append("⚠️ Low hemoglobin (Severe anemia)")
            risk_score += 3
        elif haemoglobin < 12 and age > 18:  # Assuming adult female
            remarks.append("⚠️ Low hemoglobin (Anemia)")
            risk_score += 2
        elif haemoglobin > 17.5:
            remarks.append("⚠️ High hemoglobin (Polycythemia)")
            risk_score += 2
        else:
            remarks.append("✓ Normal hemoglobin level")
        
        # Cholesterol Analysis
        if cholesterol < 200:
            remarks.append("✓ Healthy cholesterol level")
        elif cholesterol < 240:
            remarks.append("⚠️ Borderline high cholesterol")
            risk_score += 2
        else:
            remarks.append("⚠️ High cholesterol (Increased cardiovascular risk)")
            risk_score += 3
        
        # Age-based analysis
        if age > 50 and glucose > 100:
            remarks.append("⚠️ Age + glucose levels suggest metabolic monitoring needed")
            risk_score += 1
        
        # Overall recommendation
        if risk_score >= 6:
            remarks.append("\n🔴 **RECOMMENDATION**: Consult a physician immediately")
        elif risk_score >= 3:
            remarks.append("\n🟡 **RECOMMENDATION**: Schedule a checkup with your doctor")
        else:
            remarks.append("\n🟢 **RECOMMENDATION**: Maintain healthy lifestyle and regular checkups")
        
        return " | ".join(remarks)
    
    def predict_health_condition_api(self, glucose, haemoglobin, cholesterol):
        """
        Predict using external AI API (Hugging Face)
        """
        try:
            prompt = f"""Based on these medical test results, provide a health assessment:
            - Glucose: {glucose} mg/dL
            - Hemoglobin: {haemoglobin} g/dL
            - Cholesterol: {cholesterol} mg/dL
            
            Provide a brief health assessment and recommendations."""
            
            headers = {"Authorization": f"Bearer {self.hf_api_key}"}
            payload = {"inputs": prompt}
            
            response = requests.post(
                self.hf_endpoint,
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', 'No prediction available')
            
            return "API temporarily unavailable"
        except Exception as e:
            print(f"API Error: {str(e)}")
            return "Error generating prediction"
    
    def generate_prediction(self, glucose, haemoglobin, cholesterol, age):
        """
        Main method to generate health prediction
        """
        if self.use_custom_model:
            return self.predict_health_condition_custom(
                glucose, haemoglobin, cholesterol, age
            )
        else:
            return self.predict_health_condition_api(
                glucose, haemoglobin, cholesterol
            )