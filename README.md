# Social Media Manager - README

> Stack: FastAPI + Next.js + Prisma + PostgreSQL + Redis
> Timeline: 8 tuần | Team: 1-2 dev

---

## Cấu trúc Project

```
E:\SocialMediaManager-Web\
├── backend/                     # FastAPI Backend
│   ├── main.py                  # Entry point
│   ├── requirements.txt         # Python dependencies
│   ├── prisma/
│   │   ├── schema.prisma        # Database schema (23 bảng)
│   │   └── migrations/
│   ├── src/
│   │   ├── config/              # Database, Redis, Settings, Security
│   │   ├── api/routes/          # 11 route modules
│   │   ├── services/            # Business logic
│   │   │   ├── tiktok/          # TikTok API wrapper
│   │   │   ├── threads/         # Threads/Instagram API wrapper
│   │   │   ├── processors/      # Data normalization
│   │   │   ├── ai/              # OpenAI integration
│   │   │   ├── cache/           # Redis cache layer
│   │   │   └── reports/         # Excel/CSV/PDF export
│   │   ├── workers/             # Celery + Beat (cron jobs)
│   │   ├── middleware/          # Auth, RBAC, Rate limit
│   │   └── schemas/             # Pydantic models
│   └── tests/
│
├── frontend/                    # Next.js 14 + TypeScript
│   ├── src/
│   │   ├── app/                 # App Router pages
│   │   │   ├── (auth)/login/    # Login page
│   │   │   ├── (auth)/callback/ # OAuth callback
│   │   │   ├── dashboard/       # Dashboard tổng quan
│   │   │   ├── channels/        # Quản lý kênh
│   │   │   ├── videos/[id]/     # Chi tiết video + retention
│   │   │   ├── threads/[id]/    # Chi tiết bài Threads
│   │   │   ├── comments/        # Unified comments + AI
│   │   │   ├── messages/        # Unified inbox
│   │   │   ├── followers/       # Follower tracking
│   │   │   ├── reports/         # Export báo cáo
│   │   │   └── settings/        # Staff + AI + Account
│   │   ├── components/          # shadcn/ui + custom
│   │   │   ├── ui/              # Buttons, dialogs, tables...
│   │   │   ├── charts/          # Recharts wrappers
│   │   │   ├── layout/          # Sidebar, Navbar
│   │   │   └── data-table/      # TanStack Table
│   │   ├── hooks/               # Custom React hooks
│   │   ├── stores/              # Zustand stores
│   │   ├── lib/                 # API client, utils
│   │   ├── services/            # API service layer
│   │   └── types/               # TypeScript types
│   └── public/
│
├── shared/                      # Shared types/constants (FE↔BE)
├── docs/                        # Tài liệu
│   ├── PRD-SOCIAL-MEDIA-MANAGER.md  ← Start here
│   ├── TECH-STACK.md
│   ├── ER-DIAGRAM.md
│   ├── IMPLEMENTATION-PLAN.md
│   └── PROJECT-PLANNING-METHODOLOGY.md
├── docker-compose.yml           # Dev: PG + Redis + Adminer
├── .env.example                 # Template config
└── .gitignore
```

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Frontend | Next.js 14 + TypeScript + Tailwind + shadcn/ui + Recharts |
| Backend | FastAPI + Python + Prisma |
| Database | PostgreSQL (Supabase/Neon) |
| Cache | Redis (Upstash) |
| Queue | Celery + Redis Beat |
| Auth | OAuth 2.0 (TikTok + Instagram) + JWT |
| Realtime | Socket.io |
| AI | OpenAI GPT-4o-mini |
| Deploy | Vercel (FE) + Railway (BE) |

---

## Quick Start

### 1. Clone + Install
```bash
git clone <repo-url>
cd E:\SocialMediaManager-Web
```

### 2. Start Docker (Postgres + Redis)
```bash
docker-compose up -d
# Postgres: localhost:5432
# Redis: localhost:6379
# Adminer: http://localhost:8080
```

### 3. Backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env  # config DATABASE_URL, etc.
prisma generate --schema prisma/schema.prisma
prisma migrate deploy --schema prisma/schema.prisma
prisma db execute --file prisma/seed.sql --schema prisma/schema.prisma  # development only
uvicorn main:app --reload --port 8000
```

Worker đồng bộ TikTok (mở terminal khác):

```bash
cd backend
celery -A src.workers.celery_app.celery_app worker --loglevel=info --pool=solo
```

Scheduler cho refresh token, sync TikTok/Threads và report jobs (mở thêm terminal):

```bash
cd backend
celery -A src.workers.celery_app.celery_app beat --loglevel=info
```

Threads yêu cầu callback HTTPS đã đăng ký trong Meta app. Cấu hình các biến `THREADS_*` trong `backend/.env`; mẫu mặc định dùng host development `threads-sample.meta`.

Backend checks:

```bash
cd backend
pytest
# With Postgres + Redis running:
RUN_INTEGRATION_TESTS=1 pytest
```

### 4. Frontend
```bash
cd frontend
npm install
npm run dev  # http://localhost:3000
```

Browser E2E chạy production build, FastAPI ở cổng `8100` và Next.js ở cổng `3100` để tránh xung đột với môi trường development:

```bash
cd frontend
npm run test:e2e
```

Lệnh này kiểm tra đăng nhập/phục hồi session, điều hướng các trang dùng API thật, tạo report job và workflow quản lý staff. PostgreSQL và Redis phải đang chạy.

---

## API Endpoints (Preview)

```
GET    /api/v1/auth/tiktok/login       - TikTok OAuth
GET    /api/v1/auth/threads/login      - Threads OAuth
POST   /api/v1/auth/refresh            - Refresh token
POST   /api/v1/auth/logout             - Logout

GET    /api/v1/channels                - List channels
PATCH  /api/v1/channels/{id}           - Update channel
POST   /api/v1/channels/{id}/sync      - Enqueue provider sync

GET    /api/v1/videos                  - Video list
GET    /api/v1/videos/{id}             - Video detail
GET    /api/v1/videos/{id}/insights    - Insight + retention curve

GET    /api/v1/threads                 - Threads posts
GET    /api/v1/threads/{id}            - Post detail

GET    /api/v1/comments                - Comments list
POST   /api/v1/comments/{id}/replies   - Reply comment
POST   /api/v1/comments/bulk-replies   - Bulk reply
DELETE /api/v1/comments/{id}           - Delete comment

GET    /api/v1/messages/conversations  - Inbox list
GET    /api/v1/messages/conversations/{id}/messages - Message history
POST   /api/v1/messages/conversations/{id}/read     - Mark as read

GET    /api/v1/followers               - Follower list
GET    /api/v1/followers/timeseries    - Growth chart data
GET    /api/v1/followers/summary       - Stats overview

GET    /api/v1/analytics/dashboard     - Dashboard stats
GET    /api/v1/analytics/channel/{id}  - Channel overview

POST   /api/v1/reports                 - Create report
GET    /api/v1/reports/{id}            - Check progress
GET    /api/v1/reports/{id}/download   - Download file

POST   /api/v1/ai/comment-suggestions  - AI reply suggestions
POST   /api/v1/ai/conversation-suggestions - AI inbox suggestions
POST   /api/v1/ai/classifications      - Structured classification
POST   /api/v1/ai/conversation-summaries - Conversation summary

GET    /api/v1/staff                   - List staff
POST   /api/v1/staff/invitations       - Create staff
PATCH  /api/v1/staff/{id}              - Update staff
DELETE /api/v1/staff/{id}              - Delete staff
GET    /api/v1/staff/activity          - Activity log
```

---

## Database Schema (23 bảng)

### Core
- `users` - Tài khoản chủ
- `accounts` - TikTok/Threads OAuth accounts
- `channels` - Kênh đã liên kết
- `staff` + `staff_activity_logs` - Nhân viên

### TikTok
- `videos` + `video_stats` + `video_audiences` + `video_traffic_sources` + `video_retention` + `video_keywords`

### Threads
- `thread_posts` + `thread_stats`

### Comments + Messages
- `comments` + `comment_replies`
- `messages` + `message_replies`

### Analytics
- `followers` + `follower_snapshots`
- `analytics_daily` (cache)

### AI + Reports
- `ai_classifications`
- `report_jobs` + `report_files`

---

## Documentation

| File | Nội dung |
|------|----------|
| `docs/PRD-SOCIAL-MEDIA-MANAGER.md` | Product Requirements: personas, flows, wireframes, data flow |
| `docs/TECH-STACK.md` | Tech stack chi tiết + deployment |
| `docs/ER-DIAGRAM.md` | ER diagram + Prisma schema + index strategy |
| `docs/IMPLEMENTATION-PLAN.md` | 10 phases, từng task, timeline 8 tuần |
| `docs/PROJECT-PLANNING-METHODOLOGY.md` | Cách senior dev lên kế hoạch dự án |

---

## Phases Implementation

| Phase | Tuần | Nội dung |
|-------|------|----------|
| 0 | 1 | Project setup + Docker + skeleton |
| 1 | 1-2 | Auth (TikTok OAuth + Threads OAuth + Staff RBAC) |
| 2 | 2-3 | Data Pipeline (crawlers + cache + cron jobs) |
| 3 | 3-4 | Core APIs (8 module endpoints) |
| 4 | 4-5 | Dashboard UI + Charts + Realtime |
| 5 | 5 | Videos + Threads pages |
| 6 | 5-6 | Comments + Messages + Followers |
| 7 | 7 | Reports (Excel/CSV/PDF) + Time filtering |
| 8 | 7 | AI features (comment/inbox AI + spam filter) |
| 9 | 7 | Polish (loading, error, responsive, tests) |
| 10 | 8 | Deploy (Vercel + Railway) + CI/CD + Monitoring |

---

## Environment Variables

Xem file `backend/.env.example`. Key variables:
- `DATABASE_URL` - PostgreSQL connection
- `REDIS_URL` - Redis connection
- `SECRET_KEY` + `ALGORITHM` - JWT
- `CREDENTIAL_ENCRYPTION_KEY` - mã hóa token OAuth lưu trong database
- `TIKTOK_CLIENT_KEY` + `TIKTOK_CLIENT_SECRET` - TikTok OAuth
- `INSTAGRAM_APP_ID` + `INSTAGRAM_APP_SECRET` - Threads OAuth
- `OPENAI_API_KEY` - AI features
- `NEXT_PUBLIC_API_URL` - Frontend API endpoint

---

## License

Private - All rights reserved
