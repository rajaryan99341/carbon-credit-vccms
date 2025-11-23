"""
Carbon Credits Management System - Main Application
Flask-based backend for managing carbon credits, projects, and reports
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import json
import os
from datetime import datetime
from functools import wraps

# Import utilities
from utils.auth import generate_token, verify_token, hash_password, verify_password, authenticate_user
from models.model import predict_credits_needed, generate_ai_recommendation, analyze_project

app = Flask(__name__, static_folder='static', static_url_path='/static')
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
CORS(app)  # Enable CORS for frontend-backend communication

# Configuration
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
PROJECTS_FILE = os.path.join(DATA_DIR, 'projects.json')

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)


def load_projects():
    """Load projects from JSON file"""
    if os.path.exists(PROJECTS_FILE):
        with open(PROJECTS_FILE, 'r') as f:
            return json.load(f)
    return []


def save_projects(projects):
    """Save projects to JSON file"""
    with open(PROJECTS_FILE, 'w') as f:
        json.dump(projects, f, indent=2)


def login_required(f):
    """Decorator to require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token or not verify_token(token.replace('Bearer ', '')):
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function


# ==================== Routes ====================

@app.route('/')
def index():
    """Redirect to login page"""
    return redirect(url_for('login'))


@app.route('/login', methods=['GET'])
def login():
    """Login page"""
    return render_template('loginpage.html')


@app.route('/api/login', methods=['POST'])
def api_login():
    """API endpoint for login authentication"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    # Use authenticate_user from utils/auth.py
    user = authenticate_user(username, password)
    
    if user:
        # Generate JWT token
        token = generate_token({'email': user['email'], 'username': username, 'role': user['role']})
        return jsonify({
            "token": token,
            "message": "Login successful"
        }), 200
    else:
        return jsonify({
            "error": "Invalid credentials"
        }), 401


@app.route('/dashboard')
def dashboard():
    """Dashboard page"""
    return render_template('dashboard.html')


@app.route('/projects')
def projects():
    """Projects page"""
    return render_template('03_projects.html')


@app.route('/reports')
def reports():
    """Reports page"""
    return render_template('04report.html')


@app.route('/logout')
def logout():
    """Logout page"""
    return render_template('05logout.html')


# ==================== API Endpoints ====================

@app.route('/api/projects', methods=['GET'])
@login_required
def get_projects():
    """Get all projects"""
    projects = load_projects()
    return jsonify({'success': True, 'projects': projects}), 200


@app.route('/api/projects', methods=['POST'])
@login_required
def create_project():
    """Create a new project"""
    data = request.get_json()
    
    projects = load_projects()
    new_project = {
        'id': len(projects) + 1,
        'name': data.get('name'),
        'organization': data.get('organization', ''),
        'location': data.get('location', ''),
        'credits_required': data.get('credits_required', 0),
        'start_date': data.get('start_date', ''),
        'end_date': data.get('end_date', ''),
        'status': 'pending',
        'created_at': datetime.now().isoformat()
    }
    
    projects.append(new_project)
    save_projects(projects)
    
    return jsonify({'success': True, 'project': new_project}), 201


@app.route('/api/projects/<int:project_id>', methods=['GET'])
@login_required
def get_project(project_id):
    """Get a specific project"""
    projects = load_projects()
    project = next((p for p in projects if p['id'] == project_id), None)
    
    if project:
        return jsonify({'success': True, 'project': project}), 200
    return jsonify({'success': False, 'message': 'Project not found'}), 404


@app.route('/api/projects/<int:project_id>', methods=['PUT'])
@login_required
def update_project(project_id):
    """Update a project"""
    data = request.get_json()
    projects = load_projects()
    
    for i, project in enumerate(projects):
        if project['id'] == project_id:
            projects[i].update(data)
            save_projects(projects)
            return jsonify({'success': True, 'project': projects[i]}), 200
    
    return jsonify({'success': False, 'message': 'Project not found'}), 404


@app.route('/api/projects/<int:project_id>', methods=['DELETE'])
@login_required
def delete_project(project_id):
    """Delete a project"""
    projects = load_projects()
    projects = [p for p in projects if p['id'] != project_id]
    save_projects(projects)
    
    return jsonify({'success': True, 'message': 'Project deleted'}), 200


@app.route('/api/dashboard/summary', methods=['GET'])
@login_required
def get_dashboard_summary():
    """Get dashboard summary statistics"""
    projects = load_projects()
    
    total_credits = sum(p.get('credits_required', 0) for p in projects)
    approved = len([p for p in projects if p.get('status') == 'approved'])
    pending = len([p for p in projects if p.get('status') == 'pending'])
    
    summary = {
        'available_credits': 1200,  # TODO: Calculate from actual data
        'used_credits': total_credits,
        'projects_count': len(projects),
        'carbon_saved': 150,  # TODO: Calculate from actual data
        'approved_projects': approved,
        'pending_projects': pending
    }
    
    return jsonify({'success': True, 'summary': summary}), 200


@app.route('/api/ai/prediction', methods=['GET'])
@login_required
def get_ai_prediction():
    """Get AI prediction for credits needed"""
    projects = load_projects()
    usage_data = [p.get('credits_required', 0) for p in projects[-6:]]
    
    prediction = predict_credits_needed(usage_data)
    recommendation = generate_ai_recommendation(prediction)
    
    return jsonify({
        'success': True,
        'prediction': prediction,
        'recommendation': recommendation
    }), 200


@app.route('/api/ai/chat', methods=['POST'])
@login_required
def ai_chat():
    """AI chat endpoint"""
    data = request.get_json()
    message = data.get('message', '')
    
    # Simple AI response logic (can be enhanced with actual ML model)
    response = generate_ai_recommendation(message)
    
    return jsonify({
        'success': True,
        'response': response
    }), 200


@app.route('/api/reports/generate', methods=['POST'])
@login_required
def generate_report():
    """Generate a report"""
    data = request.get_json()
    report_type = data.get('type', 'summary')
    
    projects = load_projects()
    
    report = {
        'type': report_type,
        'generated_at': datetime.now().isoformat(),
        'total_projects': len(projects),
        'total_credits': sum(p.get('credits_required', 0) for p in projects),
        'projects': projects
    }
    
    return jsonify({'success': True, 'report': report}), 200


if __name__ == '__main__':
    # Initialize sample data if projects.json doesn't exist
    if not os.path.exists(PROJECTS_FILE):
        sample_projects = [
            {
                'id': 1,
                'name': 'Solar Farm A',
                'organization': 'Green Energy Corp',
                'location': 'California, USA',
                'credits_required': 120,
                'start_date': '2025-07-14',
                'end_date': '2026-07-14',
                'status': 'approved',
                'created_at': '2025-07-14T10:00:00'
            },
            {
                'id': 2,
                'name': 'Mangrove Restore',
                'organization': 'Eco Foundation',
                'location': 'Mumbai, India',
                'credits_required': 60,
                'start_date': '2025-08-02',
                'end_date': '2026-08-02',
                'status': 'pending',
                'created_at': '2025-08-02T10:00:00'
            }
        ]
        save_projects(sample_projects)
    
    app.run(debug=True, host='0.0.0.0', port=5000)

