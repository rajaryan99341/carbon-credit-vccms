/**
 * API Utility for Carbon Credits Management System
 * Handles authentication, API calls, and token management
 */

const API_BASE_URL = '/api';

// Token management
function getToken() {
    return localStorage.getItem('token');
}

function setToken(token) {
    localStorage.setItem('token', token);
}

function removeToken() {
    localStorage.removeItem('token');
}

function isAuthenticated() {
    return !!getToken();
}

// API request helper
async function apiRequest(endpoint, options = {}) {
    const token = getToken();
    const url = `${API_BASE_URL}${endpoint}`;
    
    const defaultHeaders = {
        'Content-Type': 'application/json',
    };
    
    if (token) {
        defaultHeaders['Authorization'] = `Bearer ${token}`;
    }
    
    const config = {
        ...options,
        headers: {
            ...defaultHeaders,
            ...options.headers,
        },
    };
    
    try {
        const response = await fetch(url, config);
        const data = await response.json();
        
        if (!response.ok) {
            if (response.status === 401) {
                // Unauthorized - redirect to login
                removeToken();
                window.location.href = '/login';
                throw new Error('Authentication required');
            }
            throw new Error(data.message || 'Request failed');
        }
        
        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// API Methods
const API = {
    // Authentication
    login: async (email, password) => {
        const response = await apiRequest('/login', {
            method: 'POST',
            body: JSON.stringify({ email, password }),
        });
        if (response.token) {
            setToken(response.token);
        }
        return response;
    },
    
    logout: () => {
        removeToken();
        window.location.href = '/logout';
    },
    
    // Projects
    getProjects: () => apiRequest('/projects'),
    
    createProject: (projectData) => apiRequest('/projects', {
        method: 'POST',
        body: JSON.stringify(projectData),
    }),
    
    getProject: (id) => apiRequest(`/projects/${id}`),
    
    updateProject: (id, projectData) => apiRequest(`/projects/${id}`, {
        method: 'PUT',
        body: JSON.stringify(projectData),
    }),
    
    deleteProject: (id) => apiRequest(`/projects/${id}`, {
        method: 'DELETE',
    }),
    
    // Dashboard
    getDashboardSummary: () => apiRequest('/dashboard/summary'),
    
    // AI
    getAIPrediction: () => apiRequest('/ai/prediction'),
    
    aiChat: (message) => apiRequest('/ai/chat', {
        method: 'POST',
        body: JSON.stringify({ message }),
    }),
    
    // Reports
    generateReport: (reportType = 'summary') => apiRequest('/reports/generate', {
        method: 'POST',
        body: JSON.stringify({ type: reportType }),
    }),
};

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { API, getToken, setToken, removeToken, isAuthenticated };
}

