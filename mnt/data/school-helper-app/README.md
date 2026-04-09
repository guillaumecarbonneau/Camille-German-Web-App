# School Helper Web App

Mobile-first study helper for parents and adolescents.

## What this starter includes
- Next.js frontend for parent and child views
- FastAPI backend with upload and generation endpoints
- Document parsing for PDF, TXT, MD, and image uploads
- Learning goal extraction workflow
- Parent summaries in German and English
- German cue cards
- Written-answer questions
- MCQ quiz with parent-only answer visibility
- Simple scoring and rewards endpoints
- WhatsApp share link generator in the UI
- Render deployment template

## Important note
This is a **starter repository**. It is designed to get you running quickly on GitHub + Render, with a clean structure you can extend.

The AI generation service is implemented with:
- a safe local fallback generator that works without external APIs
- an optional OpenAI integration hook you can complete with your preferred prompt logic

## Monorepo structure

```text
school-helper-app/
  frontend/   # Next.js app
  backend/    # FastAPI app
  render.yaml
  README.md
```

## Local development

### 1) Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 2) Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Frontend runs on `http://localhost:3000`
Backend runs on `http://localhost:8000`

## Render deployment
- Create a PostgreSQL database on Render
- Deploy the backend as a web service
- Deploy the frontend as a web service
- Set the environment variables listed below
- Connect the repo to GitHub for auto-deploys

## Backend environment variables
- `APP_ENV=production`
- `SECRET_KEY=replace-me`
- `DATABASE_URL=sqlite:///./school_helper.db` for local dev or your Render Postgres URL in production
- `OPENAI_API_KEY=` optional
- `FRONTEND_URL=https://your-frontend.onrender.com`
- `MAX_UPLOAD_MB=10`

## Frontend environment variables
- `NEXT_PUBLIC_API_BASE_URL=https://your-backend.onrender.com`
- `NEXT_PUBLIC_APP_URL=https://your-frontend.onrender.com`

## Notes about OCR
The backend uses `pytesseract` for image OCR. On Render, you may need a Docker-based deploy or native build support with Tesseract installed.

If you want to avoid OCR system dependencies, a good next step is switching image parsing to an API-based vision model.

## Suggested next improvements
- Add authentication for parent and child accounts
- Replace fallback generation with stronger LLM prompts
- Store generated assets and quiz attempts in PostgreSQL
- Add signed share links
- Add Apple-style mobile polish and install banner
