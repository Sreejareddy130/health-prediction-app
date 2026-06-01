from flask import Blueprint, request, jsonify
from datetime import datetime
from models import db, Patient
from validators import PatientValidator, ValidationError
from ai_service import HealthAIPrediction

api = Blueprint('api', __name__, url_prefix='/api')
ai_service = HealthAIPrediction()

# ==================== CREATE ====================
@api.route('/patients', methods=['POST'])
def create_patient():
    """Create a new patient record"""
    try:
        data = request.get_json()
        
        # Validate data
        validated_data = PatientValidator.validate_patient_data(data)
        
        # Check if email already exists
        existing_patient = Patient.query.filter_by(email=validated_data['email']).first()
        if existing_patient:
            return jsonify({'error': 'Email already exists'}), 400
        
        # Calculate age for AI prediction
        today = datetime.today().date()
        age = today.year - validated_data['date_of_birth'].year - \
              ((today.month, today.day) < (validated_data['date_of_birth'].month, 
                                           validated_data['date_of_birth'].day))
        
        # Generate AI prediction
        remarks = ai_service.generate_prediction(
            validated_data['glucose'],
            validated_data['haemoglobin'],
            validated_data['cholesterol'],
            age
        )
        
        # Create new patient
        patient = Patient(
            full_name=validated_data['full_name'],
            date_of_birth=validated_data['date_of_birth'],
            email=validated_data['email'],
            glucose=validated_data['glucose'],
            haemoglobin=validated_data['haemoglobin'],
            cholesterol=validated_data['cholesterol'],
            remarks=remarks
        )
        
        db.session.add(patient)
        db.session.commit()
        
        return jsonify({
            'message': 'Patient created successfully',
            'patient': patient.to_dict()
        }), 201
    
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Server error: {str(e)}'}), 500

# ==================== READ ====================
@api.route('/patients', methods=['GET'])
def get_all_patients():
    """Get all patient records"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        paginated = Patient.query.paginate(page=page, per_page=per_page)
        
        return jsonify({
            'patients': [p.to_dict() for p in paginated.items],
            'total': paginated.total,
            'pages': paginated.pages,
            'current_page': page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/patients/<patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Get a specific patient record"""
    try:
        patient = Patient.query.get(patient_id)
        
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        return jsonify(patient.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/patients/email/<email>', methods=['GET'])
def get_patient_by_email(email):
    """Get patient by email"""
    try:
        patient = Patient.query.filter_by(email=email.lower()).first()
        
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        return jsonify(patient.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== UPDATE ====================
@api.route('/patients/<patient_id>', methods=['PUT'])
def update_patient(patient_id):
    """Update patient record"""
    try:
        patient = Patient.query.get(patient_id)
        
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        data = request.get_json()
        
        # Validate only provided fields
        validated_data = {}
        
        if 'full_name' in data:
            PatientValidator.validate_full_name(data['full_name'])
            validated_data['full_name'] = data['full_name'].strip()
        
        if 'email' in data:
            if data['email'].lower() != patient.email:
                existing = Patient.query.filter_by(email=data['email'].lower()).first()
                if existing:
                    return jsonify({'error': 'Email already exists'}), 400
            PatientValidator.validate_email(data['email'])
            validated_data['email'] = data['email'].lower()
        
        if 'date_of_birth' in data:
            validated_data['date_of_birth'] = PatientValidator.validate_date_of_birth(
                data['date_of_birth']
            )
        
        if 'glucose' in data:
            validated_data['glucose'] = PatientValidator.validate_glucose(data['glucose'])
        
        if 'haemoglobin' in data:
            validated_data['haemoglobin'] = PatientValidator.validate_haemoglobin(
                data['haemoglobin']
            )
        
        if 'cholesterol' in data:
            validated_data['cholesterol'] = PatientValidator.validate_cholesterol(
                data['cholesterol']
            )
        
        # Update patient
        for key, value in validated_data.items():
            setattr(patient, key, value)
        
        # Regenerate remarks if health data changed
        if any(k in validated_data for k in ['glucose', 'haemoglobin', 'cholesterol']):
            today = datetime.today().date()
            age = today.year - patient.date_of_birth.year - \
                  ((today.month, today.day) < (patient.date_of_birth.month, 
                                               patient.date_of_birth.day))
            
            patient.remarks = ai_service.generate_prediction(
                patient.glucose,
                patient.haemoglobin,
                patient.cholesterol,
                age
            )
        
        patient.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Patient updated successfully',
            'patient': patient.to_dict()
        }), 200
    
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ==================== DELETE ====================
@api.route('/patients/<patient_id>', methods=['DELETE'])
def delete_patient(patient_id):
    """Delete a patient record"""
    try:
        patient = Patient.query.get(patient_id)
        
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        db.session.delete(patient)
        db.session.commit()
        
        return jsonify({'message': 'Patient deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ==================== SEARCH ====================
@api.route('/patients/search', methods=['GET'])
def search_patients():
    """Search patients by name or email"""
    try:
        query = request.args.get('query', '').strip()
        
        if not query or len(query) < 2:
            return jsonify({'error': 'Search query must be at least 2 characters'}), 400
        
        patients = Patient.query.filter(
            (Patient.full_name.ilike(f'%{query}%')) |
            (Patient.email.ilike(f'%{query}%'))
        ).all()
        
        return jsonify({
            'results': [p.to_dict() for p in patients],
            'count': len(patients)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== STATISTICS ====================
@api.route('/statistics', methods=['GET'])
def get_statistics():
    """Get general statistics"""
    try:
        total_patients = Patient.query.count()
        
        avg_glucose = db.session.query(db.func.avg(Patient.glucose)).scalar()
        avg_haemoglobin = db.session.query(db.func.avg(Patient.haemoglobin)).scalar()
        avg_cholesterol = db.session.query(db.func.avg(Patient.cholesterol)).scalar()
        
        return jsonify({
            'total_patients': total_patients,
            'average_glucose': round(avg_glucose, 2) if avg_glucose else 0,
            'average_haemoglobin': round(avg_haemoglobin, 2) if avg_haemoglobin else 0,
            'average_cholesterol': round(avg_cholesterol, 2) if avg_cholesterol else 0
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500