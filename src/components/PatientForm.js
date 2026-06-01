import React, { useState, useEffect } from 'react';
import './PatientForm.css';
import patientService from '../services/patientService';

function PatientForm({ patient, onSuccess, onCancel }) {
  const [formData, setFormData] = useState({
    full_name: '',
    date_of_birth: '',
    email: '',
    glucose: '',
    haemoglobin: '',
    cholesterol: ''
  });

  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (patient) {
      setFormData(patient);
    }
  }, [patient]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      if (patient && patient.id) {
        // Update
        await patientService.updatePatient(patient.id, formData);
        alert('Patient updated successfully!');
      } else {
        // Create
        await patientService.createPatient(formData);
        alert('Patient created successfully!');
        setFormData({
          full_name: '',
          date_of_birth: '',
          email: '',
          glucose: '',
          haemoglobin: '',
          cholesterol: ''
        });
      }
      onSuccess();
    } catch (error) {
      if (error.response && error.response.data) {
        const errorData = error.response.data.error;
        if (typeof errorData === 'object') {
          setErrors(errorData);
        } else {
          alert(`Error: ${errorData}`);
        }
      } else {
        alert('An error occurred. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="form-container">
      <h2>{patient && patient.id ? 'Edit Patient' : 'Add New Patient'}</h2>
      
      <form onSubmit={handleSubmit}>
        {/* Full Name */}
        <div className="form-group">
          <label htmlFor="full_name">Full Name *</label>
          <input
            type="text"
            id="full_name"
            name="full_name"
            value={formData.full_name}
            onChange={handleChange}
            placeholder="John Doe"
            required
          />
          {errors.full_name && <span className="error">{errors.full_name}</span>}
        </div>

        {/* Date of Birth */}
        <div className="form-group">
          <label htmlFor="date_of_birth">Date of Birth *</label>
          <input
            type="date"
            id="date_of_birth"
            name="date_of_birth"
            value={formData.date_of_birth}
            onChange={handleChange}
            required
          />
          {errors.date_of_birth && <span className="error">{errors.date_of_birth}</span>}
        </div>

        {/* Email */}
        <div className="form-group">
          <label htmlFor="email">Email Address *</label>
          <input
            type="email"
            id="email"
            name="email"
            value={formData.email}
            onChange={handleChange}
            placeholder="john@example.com"
            required
          />
          {errors.email && <span className="error">{errors.email}</span>}
        </div>

        {/* Glucose */}
        <div className="form-group">
          <label htmlFor="glucose">Glucose (mg/dL) *</label>
          <input
            type="number"
            id="glucose"
            name="glucose"
            value={formData.glucose}
            onChange={handleChange}
            placeholder="100"
            step="0.01"
            required
          />
          {errors.glucose && <span className="error">{errors.glucose}</span>}
        </div>

        {/* Haemoglobin */}
        <div className="form-group">
          <label htmlFor="haemoglobin">Haemoglobin (g/dL) *</label>
          <input
            type="number"
            id="haemoglobin"
            name="haemoglobin"
            value={formData.haemoglobin}
            onChange={handleChange}
            placeholder="14"
            step="0.01"
            required
          />
          {errors.haemoglobin && <span className="error">{errors.haemoglobin}</span>}
        </div>

        {/* Cholesterol */}
        <div className="form-group">
          <label htmlFor="cholesterol">Cholesterol (mg/dL) *</label>
          <input
            type="number"
            id="cholesterol"
            name="cholesterol"
            value={formData.cholesterol}
            onChange={handleChange}
            placeholder="200"
            step="0.01"
            required
          />
          {errors.cholesterol && <span className="error">{errors.cholesterol}</span>}
        </div>

        {/* Buttons */}
        <div className="form-buttons">
          <button type="submit" disabled={loading} className="btn-submit">
            {loading ? 'Saving...' : patient && patient.id ? 'Update Patient' : 'Create Patient'}
          </button>
          <button type="button" onClick={onCancel} className="btn-cancel">
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

export default PatientForm;