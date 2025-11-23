# Carbon Credits Management System - Backend

Backend API for the Carbon Credits Management System built with Flask.

## Project Structure

```
carbon_credit_backend/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── static/               # Static files (CSS, JS)
├── templates/            # HTML templates
│   ├── loginpage.html
│   ├── dashboard.html
│   ├── 03_projects.html
│   ├── 04report.html
│   └── 05logout.html
├── models/               # AI/ML models
│   └── model.py
├── utils/                # Utility functions
│   └── auth.py
└── data/                 # Data storage
    └── projects.json
```

## Setup Instructions

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables (optional):**
   ```bash
   export SECRET_KEY=your-secret-key
   export JWT_SECRET_KEY=your-jwt-secret-key
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

   The server will start on `http://localhost:5000`

## API Endpoints

### Authentication
- `POST /api/login` - Login and get JWT token
- `GET /logout` - Logout page

### Pages
- `GET /login` - Login page
- `GET /dashboard` - Dashboard page
- `GET /projects` - Projects page
- `GET /reports` - Reports page

### Projects API
- `GET /api/projects` - Get all projects
- `POST /api/projects` - Create new project
- `GET /api/projects/<id>` - Get specific project
- `PUT /api/projects/<id>` - Update project
- `DELETE /api/projects/<id>` - Delete project

### Dashboard API
- `GET /api/dashboard/summary` - Get dashboard summary statistics

### AI API
- `GET /api/ai/prediction` - Get AI prediction for credits needed
- `POST /api/ai/chat` - AI chat endpoint

### Reports API
- `POST /api/reports/generate` - Generate a report

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-token>
```

## Default Users

For testing purposes:
- Email: `admin@example.com`, Password: `admin123`
- Email: `user@example.com`, Password: `user123`

**Note:** In production, replace these with a proper database and secure password hashing (bcrypt/argon2).

## Features

- JWT-based authentication
- RESTful API for projects management
- AI-powered predictions and recommendations
- JSON-based data storage (can be migrated to database)
- CORS enabled for frontend integration

## Future Enhancements

- Database integration (PostgreSQL/MySQL)
- Enhanced password hashing (bcrypt/argon2)
- Role-based access control (RBAC)
- Real-time notifications
- Advanced ML models for predictions
- File upload for project documents
- Email notifications

