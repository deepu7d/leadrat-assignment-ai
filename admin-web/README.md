# Homie Admin Web

This is the internal admin dashboard for managing leads, viewing property inventory, and tracking site visits.

## Tech Stack
- React 18
- Vite
- Tailwind CSS
- shadcn/ui

## Environment Variables
The application requires the following environment variables (configured via `.env` in the root of the monorepo):
- `VITE_CRM_URL`: The URL of the CRM backend service (default: `http://localhost:8000`)

## Running Locally

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Start the dev server:**
   ```bash
   npm run dev
   ```

## Running via Docker
This service is orchestrated via the root `docker-compose.yml` file. See the main README for instructions.
