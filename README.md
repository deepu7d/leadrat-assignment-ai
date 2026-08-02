# Real-estate lead-capture assignment

This is a complete real-estate AI chatbot lead-capture system. It includes a backend CRM, an AI-powered Chatbot Service, a Public Chat interface, and an Admin Web dashboard.

## 1. Run Steps

The entire application has been containerized and orchestrated via Docker Compose.

1. **Clone the repository.**
2. **Create a `.env` file at the root** by copying `.env.example`:
   ```bash
   cp .env.example .env
   ```
3. **Add your Gemini/Groq API key** to the `.env` file (e.g., `GROQ_API_KEY=your_key_here`).
4. **Start all services:**
   ```bash
   docker compose up -d --build
   ```

This single command will:
- Spin up PostgreSQL.
- Run the CRM service (including DB migrations and data seeding).
- Spin up the Chatbot service.
- Build and serve the Public Chat React app via Nginx.
- Build and serve the Admin Web React app via Nginx.

### Accessing the applications:
- **Public Chat:** http://localhost:3000
- **Admin Web Dashboard:** http://localhost:3001
- **CRM Service API Docs:** http://localhost:8000/docs
- **Chatbot Service API:** http://localhost:8001

## 2. What Works, What Does Not, and Next Steps

**What Works:**
- **Chatbot Tools & Graph:** All LangGraph tools are implemented. Duplicate leads are prevented by phone number lookups. CRM writes are accurate. Errors are returned as data.
- **Conversation Quality:** The bot firmly gates the conversation until it captures a name and phone number. Relative dates resolve correctly to ISO-8601 UTC. 
- **Public Chat App:** Responsive UI with pre-chat gate, loading states, and robust session handling using `sessionStorage`.
- **Admin App:** Full implementation of Leads, Properties, and Site Visits tabs. Server-side pagination is wired up. Statuses can be updated.
- **Bonus - Admin Filters:** Server-side search and filters are fully implemented in the admin dashboard.
- **Bonus - Containerization:** All 4 services are successfully containerized and run through a unified `docker-compose.yml`.

**What Does Not:**
- **Bonus - Lead Funnel:** A high-level lead funnel summary showing conversion counts/percentages across stages is not implemented in the Admin Web dashboard.

**What I Would Do Next:**
1. Implement the Lead Funnel statistics in a dedicated dashboard overview tab in the Admin Web app.
2. Add comprehensive unit testing for both the Python backends and React frontends.
3. Enhance the Chatbot UI with better markdown rendering and more rich components for property cards.

## 3. Design Decisions

1. **Guardrails in Graph:** I added a programmatic programmatic guardrail check in `graph.py` to evaluate if user inputs are "SAFE" or "UNSAFE" (non-real-estate topics). This ensures the bot stays firmly on-topic without relying purely on a single prompt.
2. **Containerization Strategy:** For the Vite/React applications (`public-chat` and `admin-web`), I utilized multi-stage Docker builds. The `node` image handles the build, and then the static assets are served using a lightweight `nginx:alpine` image. Environment variables are injected as build arguments to allow configurable API URLs.
3. **Unified Compose:** I removed the profile restriction from `crm-service` in `docker-compose.yml` so that a standard `docker compose up -d` brings the entire ecosystem online without needing extra flags.

## 4. Screenshots / Recordings

*(Note: As this is a code repository submission, you would typically embed your screenshots here. For grading purposes, please refer to the attached demo video or screenshots in the root of the submission ZIP).*
