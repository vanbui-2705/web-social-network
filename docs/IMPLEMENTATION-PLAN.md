# Implementation Plan - Social Media Manager

> Timeline: 7-8 tuần | Team: 1-2 dev | Stack: FastAPI + Next.js + Prisma

---

## PHASE 0: Project Setup & Infrastructure (3-4 ngày)

### Goal
Dev environment chạy được, có database + Redis + basic project structure

### Tasks

- [ ] **0.1** Khởi tạo monorepo (4h)
  - Init folder structure theo planning
  - Git init + .gitignore (Python, Node, env, node_modules, __pycache__, .next, .env)
  - Root package.json với workspaces (nếu dùng pnpm monorepo) hoặc riêng biệt
  - Docker Compose: PostgreSQL 16 + Redis 7 + Adminer (DB admin tool)
  - `.env.example` template cho cả FE + BE
  - Files: `/docker-compose.yml`, `/.env.example`, `/.gitignore`, `/README.md`

- [ ] **0.2** Setup Backend - FastAPI + Prisma (4h)
  - Init FastAPI project với structure: `main.py`, `config/`, `models/`, `schemas/`, `services/`, `api/routes/`
  - Setup Prisma: `schema.prisma`, `prisma/` folder
  - `.env` config: DATABASE_URL, REDIS_URL, SECRET_KEY, JWT_SECRET
  - `prisma migrate dev` → tạo toàn bộ 23 bảng từ schema đã định nghĩa
  - Verify: kết nối DB được, table được tạo
  - Files: `backend/main.py`, `backend/config/`, `backend/prisma/schema.prisma`

- [ ] **0.3** Setup Shared Utilities (2h)
  - Python package shared: `database.py` (Prisma client singleton), `redis_client.py`, `security.py` (JWT encode/decode, password hash)
  - `schemas/common.py`: BaseResponse, PaginationResponse, ErrorResponse
  - Files: `backend/config/database.py`, `backend/config/redis.py`, `backend/config/security.py`, `backend/schemas/common.py`

- [ ] **0.4** Setup Frontend - Next.js skeleton (4h)
  - `npx create-next-app@latest` với TypeScript, Tailwind, App Router
  - Install shadcn/ui: npx shadcn-ui@latest init + add button, input, table, dialog, dropdown, toast, select, calendar
  - Project structure: `app/`, `components/`, `lib/`, `stores/`, `types/`
  - Layout shell: Sidebar + Navbar + Main content area
  - Dark/light theme setup (shadcn/ui có sẵn)
  - API client: `lib/api.ts` (Axios instance interceptor)
  - Files: `frontend/src/app/layout.tsx`, `frontend/src/components/layout/`

### Deliverable Phase 0
- Docker Compose chạy được: PG + Redis + Adminer
- FastAPI server start tại localhost:8000, kết nối DB thành công
- Next.js chạy tại localhost:3000, shadcn/ui components render được
- Layout sidebar + navbar đã có

### Dependencies
- Phase 0 không phụ thuộc gì

---

## PHASE 1: Authentication & Account Management (5-6 ngày)

### Goal
User đăng nhập được TikTok/Threads, quản lý accounts/channels, phân quyền staff

### Tasks

- [ ] **1.1** Backend - Auth module (3h)
  - JWT token service: generate access_token (15min) + refresh_token (7 days)
  - Password hashing: bcrypt
  - Auth middleware: dependency injection cho protected routes
  - Token refresh endpoint
  - Files: `backend/api/routes/auth.py`, `backend/services/auth_service.py`

- [ ] **1.2** Backend - OAuth TikTok (4h)
  - TikTok OAuth 2.0 flow: redirect → callback → exchange code for token
  - Lưu access_token + refresh_token vào Account table
  - Token auto-refresh trước khi expire (backend job)
  - Endpoint: GET /auth/tiktok/login, GET /auth/tiktok/callback
  - Files: `backend/api/routes/auth_tiktok.py`

- [ ] **1.3** Backend - OAuth Threads/Instagram (4h)
  - Instagram Graph API OAuth flow (Threads dùng Instagram API)
  - Tương tự TikTok: exchange code → lưu token
  - Endpoint: GET /auth/threads/login, GET /auth/threads/callback
  - Files: `backend/api/routes/auth_threads.py`

- [ ] **1.4** Backend - Staff Management (3h)
  - CRUD staff: create, list, update, delete
  - Role-based: admin (full), manager (most), editor (reply), viewer (read-only)
  - Staff login riêng (không phải OAuth)
  - RBAC middleware: check permission trước mỗi endpoint
  - Files: `backend/api/routes/staff.py`, `backend/middleware/rbac.py`

- [ ] **1.5** Backend - Account + Channel APIs (3h)
  - GET /accounts: list connected accounts
  - POST /channels: add channel từ account đã connect
  - GET /channels: list all channels
  - PUT /channels/{id}: update name, status (active/paused)
  - DELETE /channels/{id}: disconnect
  - POST /channels/{id}/switch: set active channel (session)
  - Files: `backend/api/routes/accounts.py`, `backend/api/routes/channels.py`

- [ ] **1.6** Frontend - Auth pages (4h)
  - Login page: 2 button (TikTok, Threads) + demo staff login
  - Callback handler: nhận code từ OAuth, gọi BE
  - OAuth flow: redirect to TikTok/Threads auth page → callback → store token
  - Token storage: httpOnly cookie (preferred) hoặc localStorage
  - Auth guard: redirect nếu chưa login
  - Files: `frontend/src/app/(auth)/login/page.tsx`, `frontend/src/app/(auth)/callback/page.tsx`, `frontend/src/components/auth/auth-guard.tsx`

- [ ] **1.7** Frontend - Channel management (4h)
  - Channel list page: cards hiển thị avatar + name + platform + status
  - Add channel modal: connect TikTok/Threads account
  - Channel switcher: dropdown sidebar chọn kênh đang active
  - Staff management page: table list staff + add/edit modal + role selector
  - Files: `frontend/src/app/channels/page.tsx`, `frontend/src/app/settings/staff/page.tsx`

### Deliverable Phase 1
- User đăng nhập TikTok + Threads được
- Quản lý nhiều channels, chuyển đổi giữa các channel
- Staff login + phân quyền hoạt động
- Staff activity log bắt đầu record

### Dependencies
- Phase 0: Database + Redis + project structure

---

## PHASE 2: Data Pipeline & Crawlers (5-6 ngày)

### Goal
BE tự động crawl dữ liệu TikTok/Threads, lưu vào DB, dashboard đọc được stats

### Tasks

- [ ] **2.1** TikTok Data Fetcher Service (4h)
  - Wrapper service gọi TikTok API / unofficial scraper
  - Endpoints cần implement:
    - `get_user_info(channel)` → User profile stats
    - `get_videos(channel, limit)` → Danh sách video
    - `get_video_stats(video_id)` → Stats cho 1 video
  - Rate limiting + retry logic (exponential backoff)
  - Error handling: network fail, API rate limit, token expired
  - Files: `backend/services/tiktok/fetcher.py`

- [ ] **2.2** Threads Data Fetcher Service (4h)
  - Wrapper gọi Instagram Graph API
  - Endpoints: `get_user_info`, `get_posts`, `get_post_stats`
  - Tương tự TikTok: rate limit + retry + error handling
  - Files: `backend/services/threads/fetcher.py`

- [ ] **2.3** Data Processing Services (3h)
  - `process_video_data(raw_data)`: normalize TikTok API response → Video + VideoStats + VideoAudience + VideoTrafficSource + VideoRetention + VideoKeyword
  - `process_thread_data(raw_data)`: normalize → ThreadPost + ThreadStats
  - `process_follower_data(raw_data)`: normalize → Follower records
  - Upsert logic: update nếu đã tồn tại, insert nếu mới
  - Files: `backend/services/processors/video_processor.py`, `backend/services/processors/thread_processor.py`

- [ ] **2.4** BullMQ + Redis Setup (3h)
  - Install: `fastapi[all]`, `redis`, `celery` (hoặc `arq` cho async-native)
  - Celery config: broker=Redis, backend=Redis
  - Beat scheduler: định kỳ chạy tasks
  - Tasks: `fetch_tiktok_data`, `fetch_threads_data`, `refresh_tokens`
  - Files: `backend/workers/celery_app.py`, `backend/workers/tasks.py`

- [ ] **2.5** Cron Jobs - Data Refresh (2h)
  - Schedule: mỗi 30 phút fetch stats mới cho tất cả active channels
  - Mỗi 1 giờ: fetch video/comments mới
  - Mỗi 6 giờ: full sync (tất cả videos + followers)
  - Token refresh: mỗi 1 giờ check token sắp expire → refresh tự động
  - Files: `backend/workers/beat_schedule.py`

- [ ] **2.6** Cache Layer - Redis (2h)
  - `get_channel_dashboard(channel_id, date_range)` → cache TTL 15min
  - `get_video_list(channel_id)` → cache TTL 30min
  - `get_comments(channel_id)` → cache TTL 10min
  - Cache invalidation: khi có sync mới → xóa cache tương ứng
  - Files: `backend/services/cache/dashboard_cache.py`

### Deliverable Phase 2
- BE tự động fetch data TikTok/Threads mỗi 30 phút
- Data được lưu đầy đủ vào DB: videos, stats, audiences, retention, keywords
- Cache layer hoạt động: dashboard đọc từ cache, load gần istant
- API endpoint GET /api/v1/dashboard/stats trả về data real (từ cache)

### Dependencies
- Phase 0: DB + Redis + project structure
- Phase 1: Channel management (để biết crawl cho channel nào)

---

## PHASE 3: Core API Endpoints (5-6 ngày)

### Goal
Tất cả REST APIs cho frontend consume: videos, threads, comments, messages, followers, analytics

### Tasks

- [ ] **3.1** Videos API (3h)
  - GET /api/v1/videos: list videos của channel (filter by date_range, sort, search, pagination)
  - GET /api/v1/videos/{id}: detail 1 video (stats, audience, traffic, retention, keywords)
  - Response schema: {
      id, title, thumbnail, published_at,
      stats: { views, likes, comments, shares, saves, reach, impression, avg_watch_time, completion_rate },
      audience: [{ gender, age_group, country, percentage }],
      traffic: [{ source, views, percentage }],
      retention: [{ time_point, viewers, percentage_remaining }],
      keywords: [{ keyword, search_count, percentage }]
    }
  - Files: `backend/api/routes/videos.py`, `backend/schemas/video.py`

- [ ] **3.2** Threads API (2h)
  - GET /api/v1/threads: list posts của channel (filter, sort, pagination)
  - GET /api/v1/threads/{id}: detail + stats
  - Response schema tương tự video nhưng field threads-specific
  - Files: `backend/api/routes/threads.py`, `backend/schemas/thread.py`

- [ ] **3.3** Comments API (2h)
  - GET /api/v1/comments: list (filter: channel, platform, date_range, video_id, is_replied)
  - POST /api/v1/comments/{id}/reply: trả lời comment (content, is_ai flag)
  - DELETE /api/v1/comments/{id}: xóa comment
  - POST /api/v1/comments/bulk-reply: trả lời hàng loạt [{ comment_id, content }]
  - Response: Danh sách Comment với [replies, ai_classification]
  - Files: `backend/api/routes/comments.py`

- [ ] **3.4** Messages API (2h)
  - GET /api/v1/messages: inbox chung (filter: channel, platform, status: unread/read)
  - GET /api/v1/messages/{id}: detail + conversation history (replies)
  - POST /api/v1/messages/{id}/reply: trả lời tin nhắn
  - POST /api/v1/messages/quick-reply: template reply
  - POST /api/v1/messages/{id}/mark-read: đánh dấu đã đọc
  - Files: `backend/api/routes/messages.py`

- [ ] **3.5** Followers API (2h)
  - GET /api/v1/followers: list (filter: is_active, date_range)
  - GET /api/v1/followers/growth: chart data [{ date, total, new, lost }]
  - GET /api/v1/followers/stats: { total, new_today, new_week, new_month, lost }
  - Files: `backend/api/routes/followers.py`

- [ ] **3.6** Analytics API (2h)
  - GET /api/v1/analytics/dashboard: tổng quan stats cho kênh đang active
  - GET /api/v1/analytics/channel/{id}/overview: stats chi tiết
  - Query params: start_date, end_date, granularity (day/week/month/year)
  - Response: { views, likes, comments, shares, saves, followers_gained, avg_watch_time, completion_rate }
  - Files: `backend/api/routes/analytics.py`

- [ ] **3.7** AI API Endpoints (2h)
  - POST /api/v1/ai/comment-reply: generate reply cho comment { comment_id }
  - POST /api/v1/ai/inbox-reply: generate reply cho message { message_id }
  - POST /api/v1/ai/filter-spam: classify { content } → is_spam boolean
  - POST /api/v1/ai/classify-user: { username, content } → { classification, lead_score }
  - POST /api/v1/ai/summarize: { conversation_messages } → summary text
  - Integration: OpenAI API client (gpt-4o-mini hoặc gpt-4o)
  - Files: `backend/api/routes/ai.py`, `backend/services/ai/openai_service.py`

### Deliverable Phase 3
- 7 REST API modules hoàn chỉnh: videos, threads, comments, messages, followers, analytics, ai
- Tất cả endpoints có response schema chuẩn + error handling
- Swagger/OpenAPI docs auto-generated tại /docs
- Postman collection hoặc http-client có thể test tất cả endpoints

### Dependencies
- Phase 0: DB setup
- Phase 2: Data đã có trong DB (để test APIs trả về data thật)

---

## PHASE 4: Frontend Foundation + Dashboard (5 ngày)

### Goal
Dashboard tổng quan hiển thị realtime stats, charts theo thời gian, layout hoàn chỉnh

### Tasks

- [ ] **4.1** Zustand Stores Setup (2h)
  - `useAuthStore`: user, token, channel đang active, isAuthenticated
  - `useChannelStore`: danh sách channels, active channel
  - `useDashboardStore`: date_range, platform filter
  - Files: `frontend/src/stores/auth.ts`, `frontend/src/stores/channel.ts`, `frontend/src/stores/dashboard.ts`

- [ ] **4.2** API Client Layer (2h)
  - Axios instance với interceptor: JWT token auto-attach, auto-refresh 401
  - API service functions: grouped by module (auth, videos, threads, comments, messages, followers, analytics, ai)
  - Type definitions từ BE (shared folder hoặc tự define)
  - Files: `frontend/src/lib/api-client.ts`, `frontend/src/services/*.ts`

- [ ] **4.3** Layout Components (3h)
  - Sidebar: logo + nav items (Dashboard, Videos, Threads, Comments, Messages, Followers, Reports, Settings)
  - Navbar: channel switcher dropdown, staff avatar, notifications bell
  - Responsive: mobile hamburger menu
  - Theme toggle: dark/light mode
  - Files: `frontend/src/components/layout/sidebar.tsx`, `frontend/src/components/layout/navbar.tsx`

- [ ] **4.4** Dashboard Page - Overview Cards (3h)
  - Stat cards row: Views, Likes, Comments, Shares, Saves, Followers
  - Mỗi card: label + value + trend (% so với kỳ trước) + arrow icon
  - Date range picker: Today / Yesterday / 7D / 30D / This Month / Custom
  - Platform toggle: TikTok / Threads / Both
  - Loading skeleton + error state
  - Files: `frontend/src/app/dashboard/page.tsx`

- [ ] **4.5** Dashboard Charts (4h)
  - Chart wrapper component: `components/charts/line-chart.tsx` (Recharts)
  - Views + Likes trend line chart: theo date_range (day/week/month)
  - Follower growth area chart
  - Engagement breakdown pie chart (likes%, comments%, shares%)
  - Reusable chart config: colors, tooltips, responsive
  - Files: `frontend/src/app/dashboard/charts/`, `frontend/src/components/charts/`

- [ ] **4.6** Dashboard Real-time Connection (2h)
  - Socket.io client setup
  - Channels: `dashboard:update` → nhận stats mới → auto-refresh dashboard
  - Hook: `useRealtimeDashboard(channel_id)` → connect, receive, update store
  - Reconnect logic nếu socket disconnect
  - Files: `frontend/src/hooks/use-realtime.ts`, `frontend/src/lib/socket.ts`

### Deliverable Phase 4
- Dashboard page hoàn chỉnh: stat cards + line chart + pie chart + area chart
- User chọn date_range + platform → chart update
- Realtime: socket push new data → dashboard auto refresh mà không reload
- Layout responsive: sidebar + navbar + mobile menu

### Dependencies
- Phase 1: Auth + Channel (active channel needed for dashboard)
- Phase 3: Analytics API endpoints
- Phase 2: Data trong DB + cache layer

---

## PHASE 5: Feature Modules - Videos + Threads (5-6 ngày)

### Goal
UI quản lý video TikTok + bài đăng Threads: list, detail, stats, audience, retention

### Tasks

- [ ] **5.1** Video List Page (4h)
  - DataTable: columns = thumbnail, title, published_at, views, likes, comments, shares
  - Paging + Sort (by date, views, likes) + Search by title
  - Filter: date_range, status (published/draft)
  - Click row → navigate to video detail
  - Mobile: cards layout thay vì table
  - Files: `frontend/src/app/videos/page.tsx`

- [ ] **5.2** Video Detail Page (4h)
  - Header: thumbnail + title + description + published date
  - Stats section: grid stat cards (views, likes, comments, shares, saves, reach, impression, avg_watch_time, completion_rate)
  - Retention Curve chart: x=time, y=% viewers remaining
  - Audience Section: stacked bar = gender + age_group, world map or table = country/city
  - Traffic Source: doughnut chart (FYP, Search, Profile, Following, Hashtag, Sound)
  - Keywords: table top search keywords + %
  - Best/Worst: top 3 videos của channel + so sánh
  - Files: `frontend/src/app/videos/[id]/page.tsx`

- [ ] **5.3** Reusable Chart Components (3h)
  - `components/charts/bar-chart.tsx`
  - `components/charts/doughnut-chart.tsx`
  - `components/charts/retention-curve.tsx` (custom: gradient fill, drop-off markers)
  - `components/charts/growth-chart.tsx` (area chart with gradient)
  - `components/data-table/`: bảng generic với sort/filter/pagination
  - Files: `frontend/src/components/charts/`, `frontend/src/components/data-table/`

- [ ] **5.4** Threads Page (4h)
  - List page: cards hoặc table, mỗi post = content preview + media thumbnails + date
  - Stats per post: views, likes, reply, quote, repost, share, profile clicks
  - Detail page: full content + media gallery + stats
  - Platform filter: chỉ xem Threads
  - Files: `frontend/src/app/threads/page.tsx`, `frontend/src/app/threads/[id]/page.tsx`

### Deliverable Phase 5
- Video list + detail page hoàn chỉnh với retention curve, audience, traffic source
- Threads list + detail page
- Reusable chart components cho các module khác dùng chung
- Data table component linh hoạt

### Dependencies
- Phase 4: Layout + stores + API client
- Phase 3: Videos API + Threads API

---

## PHASE 6: Feature Modules - Comments + Messages + Followers (5-6 ngày)

### Goal
Quản lý comment, inbox tập trung, follower tracking

### Tasks

- [ ] **6.1** Comments Page (3h)
  - Unified comment list: TikTok + Threads, filter by platform + video/post
  - Columns: author + avatar, content snippet, platform badge, replied status, date
  - Actions per comment: Reply button (→ inline editor), Delete button, AI suggest button
  - Inline reply editor: textarea + Send button + AI generate button
  - Bulk actions: checkbox select + bulk reply modal
  - Tabs: All / Unreplied / Spam
  - Files: `frontend/src/app/comments/page.tsx`

- [ ] **6.2** Messages / Inbox Page (4h)
  - Unified inbox: TikTok + Threads messages chung
  - Layout: danh sách conversations bên trái, chat detail bên phải
  - Conversation item: avatar + username + last message snippet + time + unread badge
  - Chat detail: message history (bubbles), input area (text + media upload)
  - Quick reply: template buttons để reply nhanh
  - AI suggest: button gợi ý câu trả lời (sidebar panel)
  - Search messages: filter by username + content
  - Status: unread count badge
  - Files: `frontend/src/app/messages/page.tsx`

- [ ] **6.3** Socket Realtime cho Messages (2h)
  - WebSocket: khi có tin nhắn mới → push vào conversation list realtime
  - FE auto-refresh conversation list + badge count
  - Typing indicator (nếu có)
  - Online status indicator
  - Files: `frontend/src/hooks/use-realtime-messages.ts`

- [ ] **6.4** Followers Page (3h)
  - Overview cards: Total followers, New (today/week/month), Lost
  - Growth chart: line chart theo date_range
  - Follower list table: avatar + username + follow date + status (active/unfollowed)
  - Search + filter followers
  - New vs Lost chart: stacked area
  - Files: `frontend/src/app/followers/page.tsx`

### Deliverable Phase 6
- Comments: list + reply + bulk reply + delete + AI suggest
- Inbox: unified list + chat detail + quick reply + media send + realtime
- Followers: overview + growth chart + list table

### Dependencies
- Phase 4: Layout + stores
- Phase 3: Comments API + Messages API + Followers API
- Phase 2: Comments + Messages data trong DB

---

## PHASE 7: Reports + Time Filtering (3-4 ngày)

### Goal
Export reports (Excel/CSV/PDF) + time range filtering toàn bộ app

### Tasks

- [ ] **7.1** Backend - Report Export Service (3h)
  - OpenPyXL (Excel), pandas (CSV), ReportLab/WeasyPrint (PDF)
  - GET /api/v1/reports/generate: tạo report job
  - GET /api/v1/reports/{job_id}/status: check progress
  - GET /api/v1/reports/{job_id}/download: download file
  - Report types: Channel overview, Video stats, Threads stats
  - Background task: Celery generate file → upload lên R2 → return URL
  - Files: `backend/services/reports/exporter.py`, `backend/api/routes/reports.py`

- [ ] **7.2** Frontend - Reports Page (3h)
  - Report builder form: chọn channel + type + format + date_range
  - Job list: table các report đã tạo + status badge + download button
  - Download link: click → download file về máy
  - Auto-refresh: poll job status mỗi 2s đến khi done
  - Files: `frontend/src/app/reports/page.tsx`

- [ ] **7.3** Frontend - Global Time Filter (2h)
  - Component `DateRangePicker` chung cho tất cả pages
  - Preset: Today, Yesterday, Last 7 days, Last 30 days, This month, Last month, Custom
  - Lưu vào Zustand store → tất cả pages đọc từ context
  - Khi đổi range → tất cả charts + tables refetch data
  - Files: `frontend/src/components/common/date-range-picker.tsx`

### Deliverable Phase 7
- Export Excel/CSV/PDF được cho channel + video + threads
- Date range filter global, apply cho tất cả pages
- Report job tracking UI

### Dependencies
- Phase 4: Layout + stores
- Phase 3: Reports API
- Phase 2: Cloudflare R2 storage

---

## PHASE 8: AI Features (2-3 ngày)

### Goal
Tích hợp AI cho comment/inbox automation

### Tasks

- [x] **8.1** Backend - AI Service Layer (2h) ✓
  - OpenAI client wrapper: method `chat_complete(system_prompt, user_message)`
  - Prompt templates:
    - `comment_reply_prompt`: generate reply dựa trên context video + comment
    - `inbox_reply_prompt`: generate reply cho message
    - `spam_detection_prompt`: classify spam
    - `lead_classification_prompt`: classify + score lead
    - `conversation_summary_prompt`: tóm tắt conversation
  - Context builder: lấy video info + channel name + user history → làm context cho AI
  - Rate limiter: giới hạn AI calls để tiết kiệm cost (vd: 100 calls/giờ/user)
  - Files: `backend/services/ai/ai_service.py`, `backend/services/ai/prompts.py`

- [x] **8.2** AI Integration vào Comments (2h) ✓
  - Khi user click "AI Suggest" → gọi POST /api/v1/ai/comment-reply
  - Kết quả: gợi ý 2-3 replies → user chọn 1 → fill vào editor
  - AI classify spam → đánh dấu "spam" badge cho comment
  - Files: `frontend/src/app/comments/components/ai-suggest.tsx`

- [x] **8.3** AI Integration vào Messages (2h) ✓
  - "AI Reply" button trong chat detail → generate reply
  - Quick reply templates có AI-enhanced
  - AI classification: classify + lead_score lưu vào AiClassification table
  - Files: `frontend/src/app/messages/components/ai-reply-panel.tsx`

- [ ] **8.4** AI Settings Page (1h)
  - Cấu hình AI behavior: enable/disable, model selection, prompt customization
  - AI usage tracking: số calls đã dùng, cost estimate
  - Files: `frontend/src/app/settings/ai/page.tsx`

### Deliverable Phase 8
- AI suggest cho comments + messages hoạt động
- Spam detection + lead classification được
- AI settings page

### Dependencies
- Phase 3: AI API endpoints (đã có trong Phase 3)
- Phase 6: Comments + Messages pages

---

## PHASE 9: Polish + Testing (3-4 ngày)

### Goal
UX polish, loading states, error handling, responsive, testing

### Tasks

- [ ] **9.1** Loading & Error States (2h)
  - Skeleton loading cho tất cả pages
  - Empty state: khi chưa có data → illustration + CTA "Connect your first account"
  - Error state: API fail → toast + retry button
  - 404 page: custom not found

- [ ] **9.2** Responsive Design (2h)
  - Test các breakpoints: 320px (mobile), 768px (tablet), 1024px+ (desktop)
  - Sidebar collapse → hamburger menu trên mobile
  - Tables → cards layout trên mobile
  - Charts resize đúng

- [ ] **9.3** Form Validation (1h)
  - Zod schema cho tất cả forms: login, add channel, create staff, reply comment
  - Error messages: inline + summary
  - Submit disable khi form invalid

- [ ] **9.4** Backend Error Handling (2h)
  - Global exception handler: catch tất cả errors → standard response format
  - Custom exceptions: NotFoundError, ValidationError, AuthError, RateLimitError
  - Consistent error response: { code, message, details }

- [ ] **9.5** Unit Tests (2h)
  - FastAPI TestClient: test auth flow, CRUD channels, API endpoints
  - Pytest fixtures: db session, mock Redis, mock external API
  - Target: core logic có test coverage ≥ 60%

### Deliverable Phase 9
- Tất cả pages có loading + error + empty states
- Responsive trên mobile
- Form validation hoàn chỉnh
- Backend error handling chuẩn
- Unit tests cho core flows

### Dependencies
- Phase 4-8: Tất cả feature pages

---

## PHASE 10: Deploy + CI/CD (1-2 ngày)

### Goal
Deploy lên production, CI/CD pipeline chạy tự động

### Tasks

- [ ] **10.1** Backend Deploy (Railway) (2h)
  - Dockerfile cho FastAPI backend
  - Railway deploy: connect GitHub repo + config env vars
  - Config: Railway PostgreSQL addon + Railway Redis addon
  - Health check endpoint: GET /health
  - Domain setup: api.domain.com

- [ ] **10.2** Frontend Deploy (Vercel) (2h)
  - Vercel connect GitHub repo
  - Config env vars: NEXT_PUBLIC_API_URL
  - Domain: app.domain.com
  - CORS config trên BE: allow domain production

- [ ] **10.3** CI/CD Pipeline (2h)
  - GitHub Actions:
    - On PR: lint (ruff + eslint) → test (pytest + vitest) → build check
    - On merge main: auto deploy FE (Vercel) + BE (Railway)
    - On tag: create release + changelog
  - Files: `.github/workflows/ci.yml`, `.github/workflows/deploy.yml`

- [ ] **10.4** Monitoring (1h)
  - Sentry: FE + BE error tracking
  - UptimeRobot: monitor /health endpoint + frontend
  - Sentry DSN config trong env

### Deliverable Phase 10
- Production URLs: api.domain.com + app.domain.com
- CI/CD: push code → auto deploy
- Error monitoring: Sentry dashboard
- Uptime monitoring

### Dependencies
- Phase 0-9: Toàn bộ codebase hoàn chỉnh

---

## TIMELINE TỔNG HỢP

```
Tuần 1:
  ├── Phases 0: Setup (3-4 ngày)
  └── Phase 1 bắt đầu: Auth (2 ngày)

Tuần 2:
  ├── Phase 1 xong: Auth + Account (3 ngày)
  └── Phase 2 bắt đầu: Data Pipeline (3 ngày)

Tuần 3:
  ├── Phase 2 xong: Crawlers + Queue (3 ngày)
  └── Phase 3 bắt đầu: Core APIs (3 ngày)

Tuần 4:
  ├── Phase 3 xong: APIs (3 ngày)
  └── Phase 4 bắt đầu: FE + Dashboard (3 ngày)

Tuần 5:
  ├── Phase 4 xong: Dashboard (3 ngày)
  └── Phase 5: Videos + Threads UI (3 ngày)

Tuần 6:
  ├── Phase 5 xong (1 ngày)
  └── Phase 6: Comments + Messages + Followers (4 ngày)

Tuần 7:
  ├── Phase 7: Reports (2 ngày)
  ├── Phase 8: AI Features (2 ngày)
  └── Phase 9: Polish (2 ngày)

Tuần 8:
  └── Phase 10: Deploy + Monitoring (1-2 ngày)
```

---

## RISK REGISTER

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| TikTok API bị chặn/block | High | High | Dùng Apify backup + cached data, có nhiều data source |
| Threads API thay đổi/limited | Medium | High | Document fallback scraper + monitor API changes |
| Rate limit TikTok/Threads | Medium | Med | BE caching strategy 30min, worker batch requests |
| Prisma Python client chưa mature | Low | Med | SQLAlchemy fallback sẵn, bảng nào cần query phức tạp → raw SQL |
| Vercel/Railway free tier hết | Low | Med | Monitor usage + có thể upgrade, hoặc switch Render |
| AI API cost vượt budget | Medium | Low | Rate limit AI calls + caching AI responses |
| OAuth flow phức tạp (TikTok approval) | Medium | High | Dùng unofficial + official hybrid, có fallback |

---

## MILESTONES

| Milestone | Week | Criteria |
|-----------|------|----------|
| M0: Infra Ready | 1 | Docker + DB + FE/BE skeleton chạy |
| M1: Auth Working | 2 | Đăng nhập TikTok/Threads + staff management OK |
| M2: Data In DB | 3 | Crawler fetch data → DB có videos, comments, followers |
| M3: APIs Ready | 4 | Swagger docs, tất cả endpoints trả data |
| M4: Dashboard Live | 5 | Stats + charts realtime, filter ngày/tuần/tháng |
| M5: All Features | 6 | Comments, Messages, Followers pages hoạt động |
| M6: AI + Reports | 7 | AI suggest + Export Excel/CSV/PDF |
| M7: Production | 8 | Deploy lên Vercel + Railway, CI/CD chạy |

---

Generated: 2026-07-13
