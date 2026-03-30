# ColdReach AI -- Cold Email Outreach Platform with AI Personalization

A full-stack, AI-powered cold email platform that generates genuinely personalized outreach at scale. Built with Next.js 14, FastAPI, Celery, PostgreSQL, and Redis, the platform researches each prospect using external data sources, then leverages Claude or GPT-4 to craft emails that reference specific details -- not generic templates.

> **Bounty submission for Relayro** -- $2,200 cold email platform bounty.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Screenshots](#screenshots)
- [Getting Started](#getting-started)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Deployment](#deployment)
- [License](#license)

---

## Overview

ColdReach AI solves the core problem of cold email: personalization at scale. Most outreach tools let you insert `{{first_name}}` and call it personalized. This platform goes further -- it pulls prospect data from Apollo.io, LinkedIn, company news, and social media, then feeds that research into an LLM to generate opening lines, pain-point references, and conversation starters that feel hand-written.

**Key differentiators:**

- **Deep prospect research pipeline** -- Apollo enrichment + web scraping + LLM-generated summaries, cached in Redis with PostgreSQL persistence
- **Dual LLM support** -- Abstracted provider layer supporting both Anthropic Claude and OpenAI GPT-4, switchable via environment variable
- **Multi-step sequences with A/B testing** -- Up to 10-step drip campaigns with per-step variant testing and automatic winner detection
- **Self-hosted tracking** -- Open/click tracking via embedded pixel and link wrapping with no third-party dependencies
- **Full compliance** -- CAN-SPAM footer, one-click unsubscribe (RFC 8058), global suppression list

---

## Features

### Lead Management
| Feature | Description |
|---|---|
| CSV Import | Upload CSV files (up to 10MB) with interactive column mapping and auto-detection |
| Manual Entry | Add individual leads through a form with validation and duplicate checking |
| Apollo Enrichment | One-click enrichment pulls company data, funding history, tech stack, and role info |
| AI Research | Full prospect research pipeline: Apollo + web scraping + LLM-generated summary |
| Duplicate Detection | Automatic deduplication by email address on import and manual creation |
| Tags & Custom Fields | Flexible tagging system and arbitrary custom field storage (JSON) |
| Search & Filters | Full-text search across name, email, company with status and source filters |
| Bulk Actions | Select multiple leads for batch enrichment or deletion |

### AI Personalization
| Feature | Description |
|---|---|
| LLM Abstraction Layer | `LLMProvider` interface with `ClaudeProvider` and `OpenAIProvider` implementations |
| Prospect Research | Aggregates Apollo data, LinkedIn posts, company news, Twitter activity into a research profile |
| Personalized Generation | LLM generates complete email bodies referencing specific prospect details |
| Template Variables | Supports `{{first_name}}`, `{{last_name}}`, `{{company}}`, `{{title}}`, `{{email}}` |
| Mock Mode | Fully functional without API keys -- mock providers return realistic placeholder content |
| Research Caching | Results cached with configurable TTL; force-refresh option available |

### Campaign & Sequence Builder
| Feature | Description |
|---|---|
| Multi-Step Sequences | Build drip campaigns with up to 10 email steps |
| Configurable Delays | Set 1-30 day delays between each step |
| A/B Testing | Per-step variant testing with separate subject lines and body templates |
| Visual Builder | Expandable step cards with drag handle, inline editing, and live preview |
| Send Scheduling | Configure send windows (e.g., 9 AM - 5 PM), timezone, weekdays-only |
| Campaign Lifecycle | Draft, Active, Paused, Completed states with validation guards |
| Auto-Pause | Campaigns auto-pause on reply, bounce, or unsubscribe |

### Email Integration
| Feature | Description |
|---|---|
| Gmail (OAuth2) | Send via Gmail API with full OAuth2 flow and token management |
| Outlook (OAuth2) | Send via Microsoft Graph API with OAuth2 flow |
| Rate Limiting | Redis-backed per-account rate limiting (default 50 emails/hour) |
| Open Tracking | Self-hosted 1x1 transparent PNG pixel injected into every email |
| Click Tracking | Link wrapping with base64-encoded destination URLs and redirect tracking |
| Bounce Detection | Failed sends automatically recorded as bounce events |
| Mock Sender | Development mode logs emails to console without external API calls |

### Analytics Dashboard
| Feature | Description |
|---|---|
| Campaign Stats | Aggregate sent, opened, clicked, replied, bounced counts and rates |
| A/B Comparison | Side-by-side variant performance with automatic winner detection |
| Conversion Funnel | Visual funnel showing drop-off at each stage (sent -> opened -> clicked -> replied) |
| Daily Volume | Bar chart showing send volume and engagement over time |
| Lead Timeline | Per-lead event timeline showing every interaction across campaigns |
| Performance Charts | Line charts tracking open rate, click rate, and reply rate trends |
| Activity Feed | Real-time feed of recent email events across all campaigns |

### Compliance
| Feature | Description |
|---|---|
| CAN-SPAM Footer | Automatic compliant footer injected into every outgoing email |
| One-Click Unsubscribe | Unsubscribe page with confirmation flow, updates lead status to `unsubscribed` |
| Global Suppression List | `UnsubscribeRecord` table prevents re-emailing opted-out addresses |
| RFC 8058 Support | List-Unsubscribe header support for one-click unsubscribe |

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Next.js 14 (App Router), TypeScript, Tailwind CSS, Radix UI, Recharts, Zustand, Lucide Icons |
| **Backend** | Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic |
| **Database** | PostgreSQL 16 |
| **Cache / Broker** | Redis 7 (caching, rate limiting, Celery broker) |
| **Workers** | Celery with Redis broker + beat scheduler |
| **AI / LLM** | Anthropic Claude (anthropic SDK), OpenAI GPT-4 (openai SDK) |
| **Email** | Google Gmail API (google-api-python-client), Microsoft Graph API (httpx + msal) |
| **Auth** | JWT (python-jose), bcrypt (passlib), OAuth2 (Gmail + Outlook) |
| **Containerization** | Docker, Docker Compose |
| **Deployment** | Vercel (frontend), Railway (backend + PostgreSQL + Redis) |

---

## Architecture

```
                    +-------------------+
                    |   Next.js 14 App  |
                    |  (Vercel / :3000) |
                    +--------+----------+
                             |
                     REST API (JWT Auth)
                             |
                    +--------v----------+
                    |   FastAPI Server   |
                    |  (Railway / :8000) |
                    +---+-----+-----+---+
                        |     |     |
           +------------+     |     +------------+
           |                  |                  |
    +------v------+   +------v------+   +-------v-------+
    | PostgreSQL   |   |   Redis     |   | Celery Worker |
    | (Data Store) |   | (Cache /    |   | (Background   |
    |              |   |  Rate Limit /|   |  Tasks)       |
    +--------------+   |  Broker)    |   +---+-----------+
                       +-------------+       |
                                             |
                            +----------------+-----------------+
                            |                |                 |
                    +-------v------+ +-------v------+ +-------v--------+
                    | Email Sending | | AI / LLM     | | Prospect       |
                    | (Gmail /      | | (Claude /     | | Research       |
                    |  Outlook /    | |  OpenAI)      | | (Apollo / Web) |
                    |  Mock)        | +---------------+ +----------------+
                    +--------------+
```

**Data flow for a campaign email:**

1. User creates a campaign with sequence steps (subject/body templates, A/B variants)
2. User assigns leads and activates the campaign
3. Celery beat scheduler picks up active campaigns and dispatches `process_campaign_step_task`
4. For each lead, the worker determines the A/B variant and schedules `send_email_task`
5. The send task checks for prospect research -- if available, the LLM personalizes the email
6. Template variables (`{{first_name}}`, etc.) are replaced in the final output
7. The email is sent via Gmail API, Outlook Graph API, or mock sender (depending on config)
8. A tracking pixel and wrapped links are injected before sending
9. Open/click events are recorded when the recipient loads the pixel or clicks a tracked link
10. Analytics are computed in real-time from the `email_events` table

---

## Screenshots

> Screenshots of the running application:

![Dashboard](screenshots/dashboard.png)
*Dashboard with stats cards, performance chart, and activity feed*

![Leads Management](screenshots/leads.png)
*Lead table with search, filters, CSV import, and detail slide-over*

![Campaign Builder](screenshots/campaign-builder.png)
*Campaign detail page with sequence builder, A/B testing, and settings sidebar*

![Analytics](screenshots/analytics.png)
*Analytics page with conversion funnel, daily volume chart, and A/B comparison table*

![Sequence Builder](screenshots/sequence-builder.png)
*Multi-step email sequence with expandable step cards and variant editing*

---

## Getting Started

### Prerequisites

- **Docker & Docker Compose** (recommended for quickest setup)
- **Node.js 20+** (for local frontend development)
- **Python 3.12+** (for local backend development)
- **PostgreSQL 16** (if running without Docker)
- **Redis 7** (if running without Docker)

### Quick Start (Docker)

```bash
# Clone the repository
git clone https://github.com/yourusername/coldreach-ai.git
cd coldreach-ai

# Copy environment file and configure
cp .env.example .env
# Edit .env with your API keys (optional -- app works with mock providers)

# Start all services
docker-compose up -d

# The app will be available at:
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs (Swagger): http://localhost:8000/docs
# API Docs (ReDoc): http://localhost:8000/redoc
```

### Local Development

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start the API server (with hot reload)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Celery Worker

```bash
# In a separate terminal, from the backend/ directory:
source venv/bin/activate

# Start the worker
celery -A app.workers.celery_app worker --loglevel=info

# Start the beat scheduler (in another terminal)
celery -A app.workers.celery_app beat --loglevel=info
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev

# The frontend will be available at http://localhost:3000
```

### Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/cold_email_platform` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT signing secret | `your-secret-key-change-in-production` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT token TTL | `30` |
| `ANTHROPIC_API_KEY` | Anthropic API key for Claude | _(optional -- falls back to mock)_ |
| `OPENAI_API_KEY` | OpenAI API key for GPT-4 | _(optional -- falls back to mock)_ |
| `LLM_PROVIDER` | Which LLM to use: `claude` or `openai` | `claude` |
| `GMAIL_CLIENT_ID` | Google OAuth client ID | _(optional)_ |
| `GMAIL_CLIENT_SECRET` | Google OAuth client secret | _(optional)_ |
| `OUTLOOK_CLIENT_ID` | Microsoft OAuth client ID | _(optional)_ |
| `OUTLOOK_CLIENT_SECRET` | Microsoft OAuth client secret | _(optional)_ |
| `OUTLOOK_TENANT_ID` | Microsoft tenant ID | `common` |
| `FRONTEND_URL` | Frontend base URL (for CORS and redirects) | `http://localhost:3000` |
| `EMAIL_RATE_LIMIT_PER_HOUR` | Max emails per account per hour | `50` |
| `TRACKING_BASE_URL` | Base URL for tracking pixel and link wrapping | `http://localhost:8000/api/v1/tracking` |
| `CELERY_BROKER_URL` | Celery broker connection string | `redis://localhost:6379/1` |
| `CELERY_RESULT_BACKEND` | Celery result backend connection string | `redis://localhost:6379/2` |

---

## API Documentation

Full interactive API documentation is available at **`/docs`** (Swagger UI) and **`/redoc`** (ReDoc) when the backend is running.

All endpoints are prefixed with `/api/v1`. Authenticated endpoints require a `Bearer` token in the `Authorization` header.

### Auth

**Register a new account:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123",
    "name": "John Doe"
  }'
```

**Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
# Returns: { "access_token": "eyJ...", "user": { ... } }
```

### Leads

**Create a lead:**
```bash
curl -X POST http://localhost:8000/api/v1/leads \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "prospect@company.com",
    "first_name": "Sarah",
    "last_name": "Chen",
    "company": "TechCorp",
    "title": "VP of Engineering"
  }'
```

**Import leads from CSV:**
```bash
curl -X POST http://localhost:8000/api/v1/leads/import \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@leads.csv"
```

**List leads with filters:**
```bash
curl "http://localhost:8000/api/v1/leads?page=1&page_size=25&search=sarah&status=active" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Enrich a lead with AI research:**
```bash
curl -X POST http://localhost:8000/api/v1/leads/{lead_id}/enrich?force=false \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Campaigns

**Create a campaign:**
```bash
curl -X POST http://localhost:8000/api/v1/campaigns \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Q2 Enterprise Outreach",
    "sender_account_type": "gmail",
    "schedule_settings": {
      "send_window": { "start": "09:00", "end": "17:00" },
      "timezone": "America/New_York",
      "weekdays_only": true
    }
  }'
```

**Add a sequence step with A/B testing:**
```bash
curl -X POST http://localhost:8000/api/v1/campaigns/{campaign_id}/steps \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "step_number": 1,
    "delay_days": 0,
    "subject_template_a": "{{first_name}}, quick question about {{company}}",
    "body_template_a": "Hi {{first_name}},\n\nI noticed {{company}} has been...",
    "subject_template_b": "Idea for {{company}}'\''s growth",
    "body_template_b": "Hi {{first_name}},\n\nAfter researching {{company}}..."
  }'
```

**Activate a campaign:**
```bash
curl -X POST http://localhost:8000/api/v1/campaigns/{campaign_id}/activate \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Analytics

**Get dashboard stats:**
```bash
curl http://localhost:8000/api/v1/analytics/dashboard \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Get campaign stats:**
```bash
curl http://localhost:8000/api/v1/analytics/campaigns/{campaign_id} \
  -H "Authorization: Bearer YOUR_TOKEN"
# Returns: { "total_sent": 1250, "open_rate": 45.2, "reply_rate": 8.7, ... }
```

**Get per-step A/B stats:**
```bash
curl http://localhost:8000/api/v1/analytics/campaigns/{campaign_id}/steps \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Get lead event timeline:**
```bash
curl http://localhost:8000/api/v1/analytics/leads/{lead_id}/timeline \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Tracking & Compliance

| Endpoint | Method | Description |
|---|---|---|
| `/api/v1/tracking/open/{event_id}.png` | GET | Open tracking pixel (returns 1x1 PNG) |
| `/api/v1/tracking/click/{event_id}?url=` | GET | Click tracking redirect |
| `/api/v1/tracking/unsubscribe/{event_id}` | GET | Unsubscribe confirmation page |
| `/api/v1/tracking/unsubscribe/{event_id}/confirm` | POST | Process unsubscribe |

---

## Project Structure

```
coldreach-ai/
├── docker-compose.yml           # Full stack orchestration
├── .env.example                 # Environment variable template
│
├── backend/
│   ├── Dockerfile               # Python 3.12 slim image
│   ├── requirements.txt         # Python dependencies
│   ├── alembic.ini              # Database migration config
│   └── app/
│       ├── main.py              # FastAPI app entry point
│       ├── core/
│       │   ├── config.py        # Pydantic settings (env vars)
│       │   ├── database.py      # SQLAlchemy engine + session
│       │   └── security.py      # JWT creation, password hashing
│       ├── models/
│       │   ├── user.py          # User model (auth + OAuth tokens)
│       │   ├── lead.py          # Lead model (contact + enrichment data)
│       │   ├── campaign.py      # Campaign model (status, schedule)
│       │   ├── sequence_step.py # Sequence step (A/B templates)
│       │   ├── email_event.py   # Email event (sent/opened/clicked/replied/bounced)
│       │   ├── prospect_research.py  # Cached research data + LLM summary
│       │   └── unsubscribe.py   # Global suppression list
│       ├── schemas/
│       │   ├── user.py          # Auth request/response schemas
│       │   ├── lead.py          # Lead CRUD schemas
│       │   ├── campaign.py      # Campaign CRUD schemas
│       │   ├── sequence_step.py # Step CRUD schemas
│       │   ├── analytics.py     # Stats + timeline schemas
│       │   └── common.py        # Shared schemas (pagination, messages)
│       ├── api/
│       │   ├── deps.py          # Dependency injection (DB, auth)
│       │   └── routes/
│       │       ├── auth.py      # Register, login, OAuth flows
│       │       ├── leads.py     # CRUD + CSV import + enrichment
│       │       ├── campaigns.py # CRUD + activate/pause lifecycle
│       │       ├── sequence_steps.py  # Step CRUD for campaigns
│       │       ├── analytics.py # Dashboard, campaign, step, lead stats
│       │       └── tracking.py  # Open pixel, click redirect, unsubscribe
│       ├── services/
│       │   ├── llm_service.py   # LLM abstraction (Claude + OpenAI + mock)
│       │   ├── email_service.py # Gmail + Outlook + mock sending + tracking
│       │   ├── research_service.py   # Apollo + web scraping + LLM summary
│       │   ├── analytics_service.py  # Stats computation engine
│       │   └── lead_service.py  # CSV parsing + bulk insert
│       ├── workers/
│       │   ├── celery_app.py    # Celery configuration
│       │   └── tasks.py         # Background tasks (send, enrich, research)
│       └── utils/               # Shared utilities
│
└── frontend/
    ├── Dockerfile               # Multi-stage Node 20 Alpine build
    ├── package.json             # Dependencies (Next.js, Radix, Recharts)
    └── src/
        ├── app/
        │   ├── layout.tsx       # Root layout with providers
        │   ├── page.tsx         # Landing / redirect
        │   ├── login/page.tsx   # Login page
        │   ├── register/page.tsx # Registration page
        │   ├── dashboard/page.tsx # Main dashboard (stats, charts, activity)
        │   ├── leads/page.tsx   # Lead management (table, import, detail)
        │   ├── campaigns/
        │   │   ├── page.tsx     # Campaign list with cards
        │   │   └── [id]/page.tsx # Campaign detail + sequence builder
        │   ├── analytics/page.tsx # Analytics (funnel, volume, A/B, timeline)
        │   └── settings/page.tsx  # Account settings + OAuth connections
        ├── components/
        │   ├── ui/
        │   │   ├── button.tsx   # Button variants (primary, outline, ghost, danger)
        │   │   ├── input.tsx    # Form input with label
        │   │   ├── badge.tsx    # Status badges with color variants
        │   │   ├── card.tsx     # Card container
        │   │   ├── modal.tsx    # Dialog modal (Radix-based)
        │   │   ├── data-table.tsx # Sortable, selectable data table
        │   │   ├── stats-card.tsx # Metric card with icon and change indicator
        │   │   ├── toast.tsx    # Toast notifications
        │   │   └── loading.tsx  # Loading spinners
        │   └── layout/
        │       ├── sidebar.tsx  # Navigation sidebar
        │       └── header.tsx   # Top header bar
        └── lib/
            ├── api.ts           # Axios API client with interceptors
            ├── auth.ts          # Auth context + token management
            ├── types.ts         # TypeScript type definitions
            ├── utils.ts         # Formatting helpers (dates, numbers)
            └── mock-data.ts     # Realistic mock data for development
```

---

## Deployment

### Vercel (Frontend)

1. Push the repo to GitHub
2. Import the project in [Vercel](https://vercel.com)
3. Set the root directory to `frontend`
4. Add the environment variable:
   ```
   NEXT_PUBLIC_API_URL=https://your-backend-url.railway.app
   ```
5. Deploy -- Vercel auto-detects Next.js and handles the build

### Railway (Backend)

1. Create a new project in [Railway](https://railway.app)
2. Add services:
   - **PostgreSQL** -- provision from Railway's database menu
   - **Redis** -- provision from Railway's database menu
   - **Backend** -- connect your GitHub repo, set root directory to `backend`
3. Set environment variables in the backend service (copy from `.env.example` and fill in production values)
4. Railway auto-detects the Dockerfile and deploys
5. Add a **Celery Worker** service pointing to the same repo/directory with the start command:
   ```
   celery -A app.workers.celery_app worker --loglevel=info
   ```

### Production Checklist

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `FRONTEND_URL` to your Vercel deployment URL
- [ ] Configure Gmail and/or Outlook OAuth credentials
- [ ] Set `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` for real AI personalization
- [ ] Update `TRACKING_BASE_URL` to your production backend URL
- [ ] Enable HTTPS on all endpoints
- [ ] Set up database backups on Railway

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
