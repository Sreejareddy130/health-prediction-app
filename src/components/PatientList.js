import React, { useState, useEffect, useCallback } from 'react';
import './PatientList.css';
import patientService from '../services/patientService';

function PatientList({ refresh, onEdit }) {
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(false);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');

  // Move fetchPatients outside useEffect to use useCallback
  const fetchPatients = useCallback(async () => {
    setLoading(true);
    try {
      const response = await patientService.getAllPatients(currentPage, 10);
      setPatients(response.data.patients);
      setTotalPages(response.data.pages);
    } catch (error) {
      alert('Error fetching patients');
    } finally {
      setLoading(false);
    }
  }, [currentPage]); // fetchPatients depends on currentPage

  // Now useEffect can include fetchPatients in dependencies
  useEffect(() => {
    fetchPatients();
  }, [fetchPatients, refresh]); // Include fetchPatients here

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) {
      fetchPatients();
      return;
    }

    try {
      const response = await patientService.searchPatients(searchQuery);
      setPatients(response.data.results);
      setTotalPages(1);
    } catch (error) {
      alert('Error searching patients');
    }
  };

  const handleDelete = async (patientId) => {
    if (window.confirm('Are you sure you want to delete this patient?')) {
      try {
        await patientService.deletePatient(patientId);
        alert('Patient deleted successfully!');
        fetchPatients();
      } catch (error) {
        alert('Error deleting patient');
      }
    }
  };

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  return (
    <div className="list-container">
      <h2>Patient Records</h2>

      {/* Search Bar */}
      <form onSubmit={handleSearch} className="search-form">
        <input
          type="text"
          placeholder="Search by name or email..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
        />
        <button type="submit">Search</button>
      </form>

      {/* Table */}
      {patients.length === 0 ? (
        <p className="no-data">No patients found. Create one to get started!</p>
      ) : (
        <div className="table-responsive">
          <table className="patients-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Glucose</th>
                <th>Hemoglobin</th>
                <th>Cholesterol</th>
                <th>Remarks</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {patients.map(patient => (
                <tr key={patient.id}>
                  <td>{patient.full_name}</td>
                  <td>{patient.email}</td>
                  <td>{patient.glucose}</td>
                  <td>{patient.haemoglobin}</td>
                  <td>{patient.cholesterol}</td>
                  <td className="remarks-cell">
                    <div className="remarks-content">
                      {patient.remarks.substring(0, 100)}...
                    </div>
                  </td>
                  <td className="actions">
                    <button 
                      className="btn-view"
                      onClick={() => onEdit(patient)}
                      title="View Details"
                    >
                      View
                    </button>
                    <button 
                      className="btn-delete"
                      onClick={() => handleDelete(patient.id)}
                      title="Delete"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="pagination">
          <button 
            onClick={() => setCurrentPage(prev => Math.max(1, prev - 1))}
            disabled={currentPage === 1}
          >
            Previous
          </button>
          <span>Page {currentPage} of {totalPages}</span>
          <button 
            onClick={() => setCurrentPage(prev => Math.min(totalPages, prev + 1))}
            disabled={currentPage === totalPages}
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}

export default PatientList;