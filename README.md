# Healthcare Backend System

A Django REST Framework backend system for managing healthcare data including patients, doctors, and their assignments.

## Features

- **JWT Authentication**: Secure user authentication using djangorestframework-simplejwt
- **Patient Management**: CRUD operations for patient records
- **Doctor Management**: CRUD operations for doctor records
- **Patient-Doctor Mapping**: Assign doctors to patients and manage relationships
- **PostgreSQL Database**: Robust database backend
- **Environment Variables**: Secure configuration management

## Tech Stack

- Django 4.2.7
- Django REST Framework 3.14.0
- djangorestframework-simplejwt 5.3.0
- PostgreSQL
- Python 3.8+

## Installation

### Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone the repository**
   ```bash
   cd whatbytes_assign
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up PostgreSQL database**
   - Create a PostgreSQL database:
     ```sql
     CREATE DATABASE healthcare_db;
     ```
   - Or use your preferred database name

6. **Configure environment variables**
   - Copy `.env.example` to `.env`:
     ```bash
     copy .env.example .env  # Windows
     cp .env.example .env    # macOS/Linux
     ```
   - Edit `.env` file with your database credentials:
     ```
     SECRET_KEY=your-secret-key-here
     DEBUG=True
     DB_NAME=healthcare_db
     DB_USER=postgres
     DB_PASSWORD=your-database-password
     DB_HOST=localhost
     DB_PORT=5432
     ```

7. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

8. **Create a superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

9. **Run the development server**
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://localhost:8000/api/`

## API Endpoints

### Authentication APIs

#### Register a new user
```
POST /api/auth/register/
Content-Type: application/json

{
    "email": "user@example.com",
    "name": "John Doe",
    "password": "securepassword123",
    "password2": "securepassword123"
}
```

#### Login
```
POST /api/auth/login/
Content-Type: application/json

{
    "email": "user@example.com",
    "password": "securepassword123"
}

Response:
{
    "access": "jwt-access-token",
    "refresh": "jwt-refresh-token"
}
```

#### Refresh Token
```
POST /api/auth/token/refresh/
Content-Type: application/json

{
    "refresh": "jwt-refresh-token"
}
```

### Patient Management APIs

All patient endpoints require authentication. Include the JWT token in the Authorization header:
```
Authorization: Bearer <access-token>
```

#### Add a new patient
```
POST /api/patients/
{
    "name": "Jane Smith",
    "age": 35,
    "gender": "F",
    "phone": "+1234567890",
    "email": "jane@example.com",
    "address": "123 Main St, City, State"
}
```

#### Get all patients (created by authenticated user)
```
GET /api/patients/
```

#### Get patient details
```
GET /api/patients/<id>/
```

#### Update patient
```
PUT /api/patients/<id>/
{
    "name": "Jane Smith Updated",
    "age": 36,
    "gender": "F",
    "phone": "+1234567890",
    "email": "jane@example.com",
    "address": "123 Main St, City, State"
}
```

#### Delete patient
```
DELETE /api/patients/<id>/
```

### Doctor Management APIs

All doctor endpoints require authentication.

#### Add a new doctor
```
POST /api/doctors/
{
    "name": "Dr. John Smith",
    "specialization": "Cardiology",
    "phone": "+1234567890",
    "email": "dr.smith@example.com"
}
```

#### Get all doctors
```
GET /api/doctors/
```

#### Get doctor details
```
GET /api/doctors/<id>/
```

#### Update doctor
```
PUT /api/doctors/<id>/
{
    "name": "Dr. John Smith",
    "specialization": "Cardiology",
    "phone": "+1234567890",
    "email": "dr.smith@example.com"
}
```

#### Delete doctor
```
DELETE /api/doctors/<id>/
```

### Patient-Doctor Mapping APIs

All mapping endpoints require authentication.

#### Assign a doctor to a patient
```
POST /api/mappings/
{
    "patient_id": 1,
    "doctor_id": 1
}
```

#### Get all patient-doctor mappings
```
GET /api/mappings/
```

#### Get all doctors assigned to a specific patient
```
GET /api/mappings/<patient_id>/
```

#### Remove a doctor from a patient
```
DELETE /api/mappings/<id>/
```

## Testing with Postman

1. **Register a new user**
   - Method: POST
   - URL: `http://localhost:8000/api/auth/register/`
   - Body: JSON with email, name, password, password2

2. **Login**
   - Method: POST
   - URL: `http://localhost:8000/api/auth/login/`
   - Body: JSON with email and password
   - Copy the `access` token from the response

3. **Access protected endpoints**
   - Add header: `Authorization: Bearer <access-token>`
   - Now you can access all patient, doctor, and mapping endpoints

## Project Structure

```
whatbytes_assign/
├── healthcare_backend/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── api/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Models

- **User**: Custom user model with email-based authentication
- **Patient**: Patient information (name, age, gender, contact details)
- **Doctor**: Doctor information (name, specialization, contact details)
- **PatientDoctorMapping**: Many-to-many relationship between patients and doctors

## Security Features

- JWT token-based authentication
- Password validation
- Environment variables for sensitive data
- CORS configuration
- User-specific patient data access

## Notes

- Patients can only be viewed/edited by the user who created them
- Doctors are shared across all users
- Patient-Doctor mappings prevent duplicate assignments
- All endpoints return JSON responses
- Pagination is enabled for list endpoints (10 items per page)

## License

This project is created for assignment purposes.

