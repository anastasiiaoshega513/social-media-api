# Social Media API

RESTful API for a simple social media platform with users, profiles, follow/unfollow, posts, likes, comments, image uploads, and optional scheduled post publishing via Celery.

## Tech Stack
- Python, Django, Django REST Framework
- PostgreSQL (Docker)
- Celery + Redis (for background tasks / scheduled publishing)
- drf-spectacular (OpenAPI/Swagger docs)

## Features
- **User registration** (create account)
- **Profiles** (bio, optionally with avatar)
- **Search users** by `username`
- **Follow / Unfollow**
- **Posts**
  - Create post (optionally with image)
  - Filter posts by `username` and `title`
  - Like / Unlike
  - Comments (list/create)
- **Scheduled posts (optional)**
  - Create a post with `scheduled_time` in the future
  - Celery publishes it automatically at that time
- **Comments**
  - List of own comments
  - Update or delete own comment

## Run locally with Docker

The recommended way to run this project locally is Docker Compose.

### 1. Clone the repository

```bash
git clone https://github.com/anastasiiaoshega513/social-media-api.git
cd social-media-api
```

### 2. Create `.env` file

Create a `.env` file in the project root.

Example:

```env
SECRET_KEY=your-secret-key

POSTGRES_PASSWORD=socialmedia
POSTGRES_USER=socialmedia
POSTGRES_DB=socialmedia
POSTGRES_HOST=db
POSTGRES_PORT=5432

CELERY_BROKER_URL=redis://redis:6379/0
```

### 3. Start the project

```bash
docker compose up --build
```

Swagger documentation will be available at:
```text
http://127.0.0.1:8000/api/doc/swagger/
```

## Local development notes

The project is configured for local development with Docker Compose.

Uploaded media files are served locally by Django when `DEBUG=True`. In production, media and static files should be served separately, for example with Nginx, Caddy, or external storage.
