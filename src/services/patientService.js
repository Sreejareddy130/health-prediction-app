import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

const patientService = {
  // Create patient
  createPatient: (patientData) => {
    return axios.post(`${API_BASE_URL}/patients`, patientData);
  },

  // Get all patients
  getAllPatients: (page = 1, perPage = 10) => {
    return axios.get(`${API_BASE_URL}/patients`, {
      params: { page, per_page: perPage }
    });
  },

  // Get single patient
  getPatient: (patientId) => {
    return axios.get(`${API_BASE_URL}/patients/${patientId}`);
  },

  // Update patient
  updatePatient: (patientId, patientData) => {
    return axios.put(`${API_BASE_URL}/patients/${patientId}`, patientData);
  },

  // Delete patient
  deletePatient: (patientId) => {
    return axios.delete(`${API_BASE_URL}/patients/${patientId}`);
  },

  // Search patients
  searchPatients: (query) => {
    return axios.get(`${API_BASE_URL}/patients/search`, {
      params: { query }
    });
  },

  // Get statistics
  getStatistics: () => {
    return axios.get(`${API_BASE_URL}/statistics`);
  }
};

export default patientService;