# Recipe to build the Game Store into a runnable image.

# 1. Start from a small official Python image.
FROM python:3.12-slim

# Keep Python output unbuffered and skip .pyc files (cleaner logs, smaller image).
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# 2. All app files will live in /app inside the container.
WORKDIR /app

# 3. Install Python dependencies first (this layer is cached unless requirements change).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the rest of the project in.
COPY . .

# 5. Gather all static files (CSS/JS/images) into STATIC_ROOT for WhiteNoise to serve.
RUN python manage.py collectstatic --noinput

# 6. The app listens on port 8000 inside the container.
EXPOSE 8000

# 7. On start: apply any DB migrations, then run gunicorn (the production web server).
CMD python manage.py migrate --noinput && \
    gunicorn gamestore.wsgi:application --bind 0.0.0.0:8000 --workers 3 --timeout 120
