# Social Media API

RESTful API for a simple social media platform: users, profiles, follow/unfollow, posts, likes, comments, image uploads, and optional scheduled post publishing via Celery.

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

## Run locally

```bash
git clone https://github.com/anastasiiaoshega513/social-media-api.git
cd airport-api

python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Run with Docker

This project can be run locally using Docker (Django + PostgreSQL).

```bash
docker compose up --build
```