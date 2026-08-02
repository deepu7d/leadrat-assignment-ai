# Homie Public Chat

This is the public-facing React application where visitors can chat with the AI assistant to find properties and book site visits.

## Tech Stack
- React 18
- Vite
- Tailwind CSS
- shadcn/ui

## Environment Variables
The application requires the following environment variables (configured via `.env` in the root of the monorepo):
- `VITE_CHATBOT_URL`: The URL of the chatbot backend service (default: `http://localhost:8001/chat`)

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
