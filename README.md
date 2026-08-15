# ⏱️ Time Tracker API

A RESTful API for tracking time spent on projects and tasks, built with Django REST Framework.

## Tech Stack

- **Django 6.0** + **Django REST Framework**
- **PostgreSQL**
- **JWT Authentication** (Simple JWT)
- **Docker** + **Docker Compose**

## Features

- JWT Authentication (register, login, logout)
- Project & Task management
- Time tracking with start/stop timer
- Time reports by project and task

## Quick Start

### With Docker (Recommended)

```bash
git clone https://github.com/Amir-Mohammadpour/time-tracker-api.git
cd time-tracker-api
cp .env.example .env
docker compose up --build
```

### Without Docker

```bash
git clone https://github.com/Amir-Mohammadpour/time-tracker-api.git
cd time-tracker-api
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

## Environment Variables

```env
SECRET_KEY=
DEBUG=
DB_NAME=
DB_USER=
DB_PASSWORD=
DB_HOST=db        # if using Docker
DB_PORT=5432
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register |
| POST | `/api/auth/login/` | Login |
| POST | `/api/auth/logout/` | Logout |
| GET/PATCH | `/api/auth/profile/` | Profile |
| GET/POST | `/api/projects/` | Projects |
| GET/POST | `/api/tasks/` | Tasks |
| POST | `/api/tracker/start/` | Start timer |
| POST | `/api/tracker/stop/` | Stop timer |
| GET | `/api/tracker/report/` | Time report |

## Docker Commands

```bash
# Start all services
docker compose up --build

# Run in background
docker compose up -d --build

# Stop all services
docker compose down

# View logs
docker compose logs -f web
```
