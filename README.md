# weather_service

## Docker Compose Quick Start

1. Ensure Docker Engine / Desktop is installed with the Compose plugin.
2. (Optional) Set custom host ports by creating a `.env` file in the repo root:

   ```bash
   echo "FRONTEND_PORT=5173" >> .env
   echo "BACKEND_PORT=8000" >> .env
   echo "HOST_HTTP_PORT=8080" >> .env
   ```

   Defaults are shown above; adjust if those ports clash with other apps. `HOST_HTTP_PORT` controls which host port nginx binds to (set it to `80` only if that port is free).

3. Build and start the stack (frontend, backend, PostgreSQL, nginx):

   ```bash
   docker-compose up --build
   ```

   - `frontend` – Vite dev server on `http://localhost:${FRONTEND_PORT:-5173}` (proxies `/api/*` to the backend)
   - `backend` – Django API on `http://localhost:${BACKEND_PORT:-8000}`
   - `db` – PostgreSQL 16
   - `nginx` – reverse proxy that serves the frontend and `/api/*` from `http://weather-service.com:${HOST_HTTP_PORT:-8080}`

4. Map the custom domain locally so the frontend is reachable at `weather-service.com`:

   ```bash
   echo "127.0.0.1 weather-service.com" | sudo tee -a /etc/hosts
   ```

5. First-time setup: run migrations after the containers are healthy.

   ```bash
   docker-compose run --rm backend python manage.py migrate
   ```

6. Stop the stack with `Ctrl+C` or `docker-compose down`. Add `-v` to drop the PostgreSQL volume.
