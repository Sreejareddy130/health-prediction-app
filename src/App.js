import React, { useState } from 'react';
import './App.css';
import PatientForm from './components/PatientForm';
import PatientList from './components/PatientList';

function App() {
  const [showForm, setShowForm] = useState(false);
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleFormSuccess = () => {
    setShowForm(false);
    setSelectedPatient(null);
    setRefreshTrigger(prev => prev + 1);
  };

  const handleEdit = (patient) => {
    setSelectedPatient(patient);
    setShowForm(true);
  };

  const handleCancel = () => {
    setShowForm(false);
    setSelectedPatient(null);
  };

  return (
    <div className="App">
      <header className="app-header">
        <h1>🏥 Health Prediction System</h1>
        <p>Manage patient health records with AI-powered predictions</p>
      </header>

      <main className="app-main">
        <div className="container">
          {!showForm ? (
            <>
              <div className="action-bar">
                <button 
                  className="btn-add-patient"
                  onClick={() => setShowForm(true)}
                >
                  ➕ Add New Patient
                </button>
              </div>
              <PatientList 
                refresh={refreshTrigger} 
                onEdit={handleEdit}
              />
            </>
          ) : (
            <PatientForm 
              patient={selectedPatient}
              onSuccess={handleFormSuccess}
              onCancel={handleCancel}
            />
          )}
        </div>
      </main>

      <footer className="app-footer">
        <p>&copy; 2024 Health Prediction System. All rights reserved.</p>
      </footer>
    </div>
  );
}

export default App;