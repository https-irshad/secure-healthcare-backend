# Secure Healthcare Backend

This project implements a secure healthcare backend using Django, Django REST Framework (DRF), and PostgreSQL. It provides APIs for managing users, patients, doctors, and their mappings.

## Features

- User authentication and authorization using JWT (djangorestframework-simplejwt)
- CRUD operations for Patients (owner-restricted)
- CRUD operations for Doctors (authenticated for write, public for read)
- Mapping doctors to patients with uniqueness constraints
- PostgreSQL database with Docker Compose setup
- Environment variable based configuration
- Unit tests for core functionalities

## Project Structure

```
.env.example
docker-compose.yml
Dockerfile
manage.py
requirements.txt
README.md
postman_collection.json
config/
├── __init__.py
├── asgi.py
├── settings.py
├── urls.py
└── wsgi.py
doctors/
├── __init__.py
├── admin.py
├── apps.py
├── models.py
├── serializers.py
├── tests.py
├── urls.py
└── views.py
mappings/
├── __init__.py
├── admin.py
├── apps.py
├── models.py
├── serializers.py
├── tests.py
├── urls.py
└── views.py
patients/
├── __init__.py
├── admin.py
├── apps.py
├── models.py
├── permissions.py
├── serializers.py
├── tests.py
├── urls.py
└── views.py
users/
├── __init__.py
├── admin.py
├── apps.py
├── models.py
├── serializers.py
├── tests.py
├── urls.py
└── views.py
```

## Setup and Run Instructions

### 1. Prerequisites

- Docker and Docker Compose installed
- Python 3.11+

### 2. Environment Variables

Create a `.env` file in the project root directory by copying `.env.example` and filling in the values. **Ensure you generate a strong `DJANGO_SECRET_KEY` for production.**

```bash
cp .env.example .env
```

Example `.env` content:

```
DJANGO_SECRET_KEY=your_super_secret_key_here # IMPORTANT: Change this in production!
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DATABASE_URL=postgres://user:password@db:5432/healthcare

SIMPLE_JWT_ACCESS_TOKEN_LIFETIME=3600
SIMPLE_JWT_REFRESH_TOKEN_LIFETIME=86400
```

### 3. Build and Start with Docker Compose

Navigate to the project root directory and run:

```bash
docker-compose build
docker-compose up -d
```

This will build the Docker images, start the PostgreSQL database, and the Django web application. The Django app will automatically run migrations on startup.

### 4. Create Migrations (if models change)

If you make changes to the models, you'll need to create new migrations:

```bash
docker-compose run --rm web python manage.py makemigrations users patients doctors mappings
```

Then apply them (this is also done automatically on `docker-compose up`):

```bash
docker-compose run --rm web python manage.py migrate
```

### 5. Create a Superuser

To access the Django admin panel, create a superuser:

```bash
docker-compose run --rm web python manage.py createsuperuser
```

### 6. Run Tests

To run the unit tests:

```bash
docker-compose run --rm web pytest
```

### 7. Local Development (without Docker Compose for Django app)

If you prefer to run the Django app locally (e.g., for faster development cycles), you can do the following:

1.  **Start the PostgreSQL container:**
    ```bash
    docker-compose up -d db
    ```
2.  **Create a Python virtual environment and install dependencies:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```
3.  **Ensure your `.env` file points to the Dockerized PostgreSQL:**
    `DATABASE_URL=postgres://user:password@localhost:5432/healthcare` (Note: `localhost` instead of `db`)
4.  **Run migrations:**
    ```bash
    python manage.py migrate
    ```
5.  **Run the Django development server:**
    ```bash
    python manage.py runserver
    ```

## API Endpoints

The API is accessible at `http://localhost:8000/api/`.

-   **User Authentication**
    -   `POST /api/auth/register/`: Register a new user.
    -   `POST /api/auth/login/`: Obtain JWT access and refresh tokens.
    -   `POST /api/auth/login/refresh/`: Refresh access token.

-   **Patients**
    -   `GET /api/patients/`: List patients (authenticated user's only).
    -   `POST /api/patients/`: Create a new patient.
    -   `GET /api/patients/<id>/`: Retrieve a specific patient.
    -   `PUT /api/patients/<id>/`: Update a patient.
    -   `DELETE /api/patients/<id>/`: Delete a patient.

-   **Doctors**
    -   `GET /api/doctors/`: List doctors (public).
    -   `POST /api/doctors/`: Create a new doctor (authenticated).
    -   `GET /api/doctors/<id>/`: Retrieve a specific doctor.
    -   `PUT /api/doctors/<id>/`: Update a doctor.
    -   `DELETE /api/doctors/<id>/`: Delete a doctor.

-   **Mappings**
    -   `GET /api/mappings/`: List mappings (authenticated user's patients only).
    -   `POST /api/mappings/`: Create a new mapping.
    -   `DELETE /api/mappings/<id>/`: Delete a mapping.
    -   `GET /api/mappings/<patient_id>/doctors/`: List doctors assigned to a specific patient.

## Postman Collection

Import the `postman_collection.json` file into Postman to test all endpoints. It includes example requests for registration, login, CRUD operations, and error cases.

## Security Notes

-   **SECRET_KEY**: The `DJANGO_SECRET_KEY` in your `.env` file is critical for security. **Never commit it to version control.** For production, ensure it's a long, random string and consider using a dedicated secret management service.
-   **DEBUG**: Set `DEBUG=False` in production environments.
-   **ALLOWED_HOSTS**: Configure `ALLOWED_HOSTS` appropriately for your production domain.
-   **Database Credentials**: Ensure your `DATABASE_URL` credentials are secure and not exposed.

## Example Requests/Responses

### User Registration (POST /api/auth/register/)

**Request:**

```json
{
    "username": "testuser",
    "email": "test@example.com",
    "password": "securepassword123",
    "password2": "securepassword123",
    "first_name": "Test",
    "last_name": "User"
}
```

**Response (201 Created):**

```json
{
    "username": "testuser",
    "email": "test@example.com",
    "first_name": "Test",
    "last_name": "User"
}
```

### User Login (POST /api/auth/login/)

**Request:**

```json
{
    "username": "testuser",
    "password": "securepassword123"
}
```

**Response (200 OK):**

```json
{
    "refresh": "eyJ...",
    "access": "eyJ..."
}
```

### Create Patient (POST /api/patients/)

**Request (with Authorization: Bearer <access_token>):**

```json
{
    "first_name": "Alice",
    "last_name": "Smith",
    "dob": "1990-05-15",
    "gender": "F",
    "contact_phone": "+15551234567",
    "email": "alice.smith@example.com",
    "address": "123 Main St, Anytown"
}
```

**Response (201 Created):**

```json
{
    "id": 1,
    "first_name": "Alice",
    "last_name": "Smith",
    "dob": "1990-05-15",
    "gender": "F",
    "contact_phone": "+15551234567",
    "email": "alice.smith@example.com",
    "address": "123 Main St, Anytown",
    "created_by": 1, # User ID
    "created_at": "2023-10-27T10:00:00.123456Z",
    "updated_at": "2023-10-27T10:00:00.123456Z"
}
```

### Create Patient (400 Bad Request - Invalid Email)

**Request (with Authorization: Bearer <access_token>):**

```json
{
    "first_name": "Bob",
    "last_name": "Johnson",
    "gender": "M",
    "contact_phone": "+15559876543",
    "email": "invalid-email",
    "address": "456 Oak Ave"
}
```

**Response (400 Bad Request):**

```json
{
    "email": [
        "Enter a valid email address."
    ]
}
```
