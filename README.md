# Vyapar Sahayak — AI WhatsApp Business Assistant for Indian SMEs

AI-powered WhatsApp bookkeeping assistant for Indian small businesses (kirana stores, shops). Voice-first, Hindi/Hinglish support.

## Architecture

```
┌──────────────┬──────────────────┬───────────────────────────┐
│  WhatsApp    │  Admin Dashboard │  Shop Owner Web App (PWA) │
│  Bot         │  (React)         │  (React)                  │
├──────────────┴──────────────────┴───────────────────────────┤
│              SHARED BACKEND (FastAPI + PostgreSQL)            │
└──────────────────────────────────────────────────────────────┘
```

## Tech Stack

- **Backend**: Python 3.12, FastAPI, SQLAlchemy (async), PostgreSQL, Redis, Celery
- **AI**: Groq (primary) → Gemini (fallback), faster-whisper for voice
- **Admin Dashboard**: React 18, TypeScript, Tailwind CSS, Recharts
- **Owner App**: React 18 PWA, TypeScript, Tailwind CSS, Recharts

## Quick Start

```bash
# Start all services
cd docker && docker-compose up -d

# Or run locally:
# Backend
cd backend
pip install -e ".[dev]"
cp .env.example .env
make migrate
make seed
make dev

# Admin Dashboard
cd admin-dashboard
npm install
npm run dev  # http://localhost:5173

# Owner App
cd owner-app
npm install
npm run dev  # http://localhost:5174
```

## Default Credentials

- Admin: `admin` / `admin123`
- Owner: Use any seeded phone number with OTP flow

## Project Structure

- `backend/` — Python FastAPI backend
- `admin-dashboard/` — React admin monitoring dashboard
- `owner-app/` — React PWA for shop owners
- `docker/` — Docker Compose + Dockerfiles
