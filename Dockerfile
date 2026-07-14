# This file is the recipe Docker follows to build my whole app into one image it can run

# I start from a small official Python image so the container stays lightweight
FROM python:3.12-slim

# These keep the logs clean and stop Python from writing .pyc files I do not need
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Everything in my app lives in /app inside the container.
WORKDIR /app

# I install the requirements first, on their own. Docker caches this step so if I only
# change my code (and not the requirements) the next rebuild is much faster
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the rest of my project in.
COPY . .

# collectstatic gathers all my CSS/JS/images into one folder so WhiteNoise can serve them
RUN python manage.py collectstatic --noinput

# The app listens on port 8000 inside the container
EXPOSE 8000

# When the container starts it applies any database migrations and then runs gunicorn which is the real web server I use in production instead of the runserver
CMD python manage.py migrate --noinput && \
    gunicorn gamestore.wsgi:application --bind 0.0.0.0:8000 --workers 3 --timeout 120
