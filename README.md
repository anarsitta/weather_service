# weather_service

## Docker Compose Quick Start

1. Ensure Docker Engine / Desktop is installed with the Compose plugin.
2. Build and start the stack (frontend, backend, PostgreSQL, nginx proxy):

   ```bash
   docker-compose up --build
   ```

   - `frontend` – Vite dev server exposed through nginx
   - `backend` – Django API running on gunicorn/dev server
   - `db` – PostgreSQL 16
   - `nginx` – reverse proxy that exposes `http://weather-service.com` locally (add to `/etc/hosts`)

3. First-time setup: run migrations after the containers are healthy.

   ```bash
   docker-compose run --rm backend python manage.py migrate
   ```

4. Stop stack with `Ctrl+C` or `docker-compose down`. Add `-v` to drop the PostgreSQL volume.
