from datetime import datetime, date
from email_validator import validate_email, EmailNotValidError
import re

class ValidationError(Exception):
    """Custom validation error"""
    pass

class PatientValidator:
    """Validates patient data"""
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        try:
            validate_email(email)
            return True
        except EmailNotValidError as e:
            raise ValidationError(f"Invalid email: {str(e)}")
    
    @staticmethod
    def validate_full_name(name):
        """Validate full name (no numbers, length check)"""
        if not name or len(name.strip()) < 2:
            raise ValidationError("Full name must be at least 2 characters")
        
        if not re.match(r"^[a-zA-Z\s'-]+$", name):
            raise ValidationError("Full name should only contain letters, spaces, hyphens, and apostrophes")
        
        return True
    
    @staticmethod
    def validate_date_of_birth(dob_string):
        """Validate date of birth"""
        try:
            dob = datetime.strptime(dob_string, '%Y-%m-%d').date()
            
            # Check if date is not in future
            if dob >= date.today():
                raise ValidationError("Date of birth cannot be a future date")
            
            # Check if person is at least 1 year old
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            
            if age < 1:
                raise ValidationError("Patient must be at least 1 year old")
            
            if age > 150:
                raise ValidationError("Please enter a valid date of birth")
            
            return dob
        except ValueError:
            raise ValidationError("Invalid date format. Use YYYY-MM-DD")
    
    @staticmethod
    def validate_glucose(glucose):
        """Validate glucose level (numeric, reasonable range)"""
        try:
            glucose_val = float(glucose)
            if glucose_val < 20 or glucose_val > 600:
                raise ValidationError("Glucose level should be between 20-600 mg/dL")
            return glucose_val
        except ValueError:
            raise ValidationError("Glucose must be a numeric value")
    
    @staticmethod
    def validate_haemoglobin(hb):
        """Validate haemoglobin level"""
        try:
            hb_val = float(hb)
            if hb_val < 4 or hb_val > 20:
                raise ValidationError("Haemoglobin should be between 4-20 g/dL")
            return hb_val
        except ValueError:
            raise ValidationError("Haemoglobin must be a numeric value")
    
    @staticmethod
    def validate_cholesterol(chol):
        """Validate cholesterol level"""
        try:
            chol_val = float(chol)
            if chol_val < 100 or chol_val > 400:
                raise ValidationError("Cholesterol should be between 100-400 mg/dL")
            return chol_val
        except ValueError:
            raise ValidationError("Cholesterol must be a numeric value")
    
    @classmethod
    def validate_patient_data(cls, data):
        """Validate all patient data"""
        errors = {}
        validated_data = {}
        
        # Validate full name
        try:
            cls.validate_full_name(data.get('full_name', ''))
            validated_data['full_name'] = data.get('full_name').strip()
        except ValidationError as e:
            errors['full_name'] = str(e)
        
        # Validate email
        try:
            cls.validate_email(data.get('email', ''))
            validated_data['email'] = data.get('email').lower()
        except ValidationError as e:
            errors['email'] = str(e)
        
        # Validate DOB
        try:
            validated_data['date_of_birth'] = cls.validate_date_of_birth(
                data.get('date_of_birth', '')
            )
        except ValidationError as e:
            errors['date_of_birth'] = str(e)
        
        # Validate glucose
        try:
            validated_data['glucose'] = cls.validate_glucose(data.get('glucose', ''))
        except ValidationError as e:
            errors['glucose'] = str(e)
        
        # Validate haemoglobin
        try:
            validated_data['haemoglobin'] = cls.validate_haemoglobin(data.get('haemoglobin', ''))
        except ValidationError as e:
            errors['haemoglobin'] = str(e)
        
        # Validate cholesterol
        try:
            validated_data['cholesterol'] = cls.validate_cholesterol(data.get('cholesterol', ''))
        except ValidationError as e:
            errors['cholesterol'] = str(e)
        
        if errors:
            raise ValidationError(errors)
        
        return validated_data