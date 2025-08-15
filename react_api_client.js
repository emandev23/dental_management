/**
 * React API Client for Dental Management System
 * This file provides a clean interface for your React frontend to interact with the Django APIs
 */

class DentalManagementAPI {
    constructor(baseURL = 'http://localhost:8000') {
        this.baseURL = baseURL;
        this.token = localStorage.getItem('auth_token') || null;
    }

    // Set authentication token
    setToken(token) {
        this.token = token;
        localStorage.setItem('auth_token', token);
    }

    // Clear authentication token
    clearToken() {
        this.token = null;
        localStorage.removeItem('auth_token');
    }

    // Get headers with authentication
    getHeaders() {
        const headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        };
        
        if (this.token) {
            headers['Authorization'] = `Token ${this.token}`;
        }
        
        return headers;
    }

    // Generic request method
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: this.getHeaders(),
            ...options,
        };

        try {
            const response = await fetch(url, config);
            
            // Handle different response types
            if (response.headers.get('content-type')?.includes('application/json')) {
                const data = await response.json();
                
                if (!response.ok) {
                    throw new Error(data.message || `HTTP ${response.status}`);
                }
                
                return data;
            } else {
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }
                return await response.text();
            }
        } catch (error) {
            console.error(`API Error (${endpoint}):`, error);
            throw error;
        }
    }

    // Authentication endpoints
    async login(emailOrUsername, password) {
        const data = await this.request('/api/auth/login/', {
            method: 'POST',
            body: JSON.stringify({ email: emailOrUsername, password }),
        });
        
        if (data.token) {
            this.setToken(data.token);
        }
        
        return data;
    }

    async logout() {
        try {
            await this.request('/api/auth/logout/', { method: 'POST' });
        } finally {
            this.clearToken();
        }
    }

    async getCurrentUser() {
        return await this.request('/api/auth/users/me/');
    }

    // Patient endpoints
    async getPatients(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const endpoint = `/api/patients/${queryString ? `?${queryString}` : ''}`;
        return await this.request(endpoint);
    }

    async getPatient(id) {
        return await this.request(`/api/patients/${id}/`);
    }

    async createPatient(patientData) {
        return await this.request('/api/patients/', {
            method: 'POST',
            body: JSON.stringify(patientData),
        });
    }

    async updatePatient(id, patientData) {
        return await this.request(`/api/patients/${id}/`, {
            method: 'PUT',
            body: JSON.stringify(patientData),
        });
    }

    async deletePatient(id) {
        return await this.request(`/api/patients/${id}/`, {
            method: 'DELETE',
        });
    }

    // Appointment endpoints
    async getAppointments(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const endpoint = `/api/appointments/appointments/${queryString ? `?${queryString}` : ''}`;
        return await this.request(endpoint);
    }

    async getAppointment(id) {
        return await this.request(`/api/appointments/appointments/${id}/`);
    }

    async createAppointment(appointmentData) {
        return await this.request('/api/appointments/appointments/', {
            method: 'POST',
            body: JSON.stringify(appointmentData),
        });
    }

    async updateAppointment(id, appointmentData) {
        return await this.request(`/api/appointments/appointments/${id}/`, {
            method: 'PUT',
            body: JSON.stringify(appointmentData),
        });
    }

    async deleteAppointment(id) {
        return await this.request(`/api/appointments/appointments/${id}/`, {
            method: 'DELETE',
        });
    }

    async getTimeslots(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const endpoint = `/api/appointments/time-slots/${queryString ? `?${queryString}` : ''}`;
        return await this.request(endpoint);
    }

    // Treatment endpoints
    async getTreatmentPlans(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const endpoint = `/api/treatments/treatment-plans/${queryString ? `?${queryString}` : ''}`;
        return await this.request(endpoint);
    }

    async getTreatmentPlan(id) {
        return await this.request(`/api/treatments/treatment-plans/${id}/`);
    }

    async createTreatmentPlan(treatmentData) {
        return await this.request('/api/treatments/treatment-plans/', {
            method: 'POST',
            body: JSON.stringify(treatmentData),
        });
    }

    async getProcedures(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const endpoint = `/api/treatments/procedures/${queryString ? `?${queryString}` : ''}`;
        return await this.request(endpoint);
    }

    // Billing endpoints
    async getInvoices(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const endpoint = `/api/billing/invoices/${queryString ? `?${queryString}` : ''}`;
        return await this.request(endpoint);
    }

    async getInvoice(id) {
        return await this.request(`/api/billing/invoices/${id}/`);
    }

    async createInvoice(invoiceData) {
        return await this.request('/api/billing/invoices/', {
            method: 'POST',
            body: JSON.stringify(invoiceData),
        });
    }

    async getPaymentMethods() {
        return await this.request('/api/billing/payment-methods/');
    }

    // Document endpoints
    async getPatientDocuments(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const endpoint = `/api/documents/patient-documents/${queryString ? `?${queryString}` : ''}`;
        return await this.request(endpoint);
    }

    async getDocumentTypes() {
        return await this.request('/api/documents/document-types/');
    }

    // Core endpoints
    async getCabinets() {
        return await this.request('/api/cabinets/');
    }

    async getSystemInfo() {
        return await this.request('/api/system/info/');
    }

    // Utility methods
    isAuthenticated() {
        return !!this.token;
    }

    getToken() {
        return this.token;
    }
}

// React Hook for API usage
export const useAPI = () => {
    const api = new DentalManagementAPI();
    
    return {
        // Authentication
        login: api.login.bind(api),
        logout: api.logout.bind(api),
        getCurrentUser: api.getCurrentUser.bind(api),
        
        // Patients
        getPatients: api.getPatients.bind(api),
        getPatient: api.getPatient.bind(api),
        createPatient: api.createPatient.bind(api),
        updatePatient: api.updatePatient.bind(api),
        deletePatient: api.deletePatient.bind(api),
        
        // Appointments
        getAppointments: api.getAppointments.bind(api),
        getAppointment: api.getAppointment.bind(api),
        createAppointment: api.createAppointment.bind(api),
        updateAppointment: api.updateAppointment.bind(api),
        deleteAppointment: api.deleteAppointment.bind(api),
        getTimeslots: api.getTimeslots.bind(api),
        
        // Treatments
        getTreatmentPlans: api.getTreatmentPlans.bind(api),
        getTreatmentPlan: api.getTreatmentPlan.bind(api),
        createTreatmentPlan: api.createTreatmentPlan.bind(api),
        getProcedures: api.getProcedures.bind(api),
        
        // Billing
        getInvoices: api.getInvoices.bind(api),
        getInvoice: api.getInvoice.bind(api),
        createInvoice: api.createInvoice.bind(api),
        getPaymentMethods: api.getPaymentMethods.bind(api),
        
        // Documents
        getPatientDocuments: api.getPatientDocuments.bind(api),
        getDocumentTypes: api.getDocumentTypes.bind(api),
        
        // Core
        getCabinets: api.getCabinets.bind(api),
        getSystemInfo: api.getSystemInfo.bind(api),
        
        // Utilities
        isAuthenticated: api.isAuthenticated.bind(api),
        getToken: api.getToken.bind(api),
    };
};

// Export the class for direct usage
export default DentalManagementAPI;

// Example usage in React component:
/*
import React, { useState, useEffect } from 'react';
import { useAPI } from './react_api_client';

function PatientsList() {
    const [patients, setPatients] = useState([]);
    const [loading, setLoading] = useState(true);
    const api = useAPI();

    useEffect(() => {
        const fetchPatients = async () => {
            try {
                const data = await api.getPatients();
                setPatients(data);
            } catch (error) {
                console.error('Failed to fetch patients:', error);
            } finally {
                setLoading(false);
            }
        };

        fetchPatients();
    }, []);

    if (loading) return <div>Loading...</div>;

    return (
        <div>
            <h2>Patients ({patients.length})</h2>
            {patients.map(patient => (
                <div key={patient.id}>
                    {patient.first_name} {patient.last_name}
                </div>
            ))}
        </div>
    );
}
*/
