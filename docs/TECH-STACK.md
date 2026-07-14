# Social Media Manager - Tech Stack Recommendation

> Dự án: Hệ thống quản lý TikTok + Threads (kiểu Pancake)
> Quy mô: SME / Startup
> Ngân sách: Free tier APIs

---

## Architecture Tổng quan

```
[Browser Next.js + Tailwind]
       |
   [Next.js API Routes]
       |
   [NestJS Backend]
       |
   [BullMQ Workers] - Crawl TikTok/Threads data định kỳ
       |
   [PostgreSQL] + [Redis Cache]
       |
   [TikTok SDK / Apify] + [Instagram Graph API]
```

---

## 1. FRONTEND

### Core: Next.js 14 (App Router) + TypeScript
- SSR/ISR cho dashboard performance, SEO
- Built-in API routes cho proxy
- Free deploy: Vercel Hobby

### UI: shadcn/ui + Radix UI + Tailwind CSS v3
- Tất cả component cao cấp: Dialog, Dropdown, DataTable, Sheet, Toast
- Dark/light theme sẵn có
- 100% customizable

### Charts: Recharts
- LineChart, AreaChart, BarChart, PieChart
- Responsive, animation mượt
- Phù hợp retention curve, growth charts

### Data Table: TanStack Table (React Table v8)
- Sort / Filter / Pagination / Column visibility
- Virtual scroll cho danh sách lớn (comments, videos)

### Form: React Hook Form + Zod
- Validation type-safe
- Performance tốt với form phức tạp

### State:
- TanStack Query (React Query) - server state, caching
- Zustand - client global state

### File Upload: React Dropzone + Cloudflare R2
- Upload ảnh/video khi compose

### i18n: next-intl (nếu cần đa ngôn ngữ)

---

## 2. BACKEND

### Framework: NestJS (Node.js + TypeScript)
- Modular architecture - mỗi feature là 1 module riêng
- Guards, Interceptors, Pipes có sẵn - bảo mật + validation tự động
- TypeScript strongly typed - phù hợp BE có kinh nghiệm

### Augmentation: Fastify adapter (thay Express)
- Nhanh hơn Express ~20-30%
- Type-safe

### Auth: Passport.js + JWT + OAuth2
- TikTok OAuth strategy (custom)
- Instagram/Facebook OAuth strategy (Threads)
- RBAC (Role-Based Access Control) cho staff:
  - admin, manager, editor, viewer

### ORM: Prisma
- Type-safe queries
- Migration tự động
- PostgreSQL tốt

### Queue: BullMQ + Redis
- Background workers crawl data TikTok/Threads
- Cron jobs: refresh stats mỗi 15-30 phút
- Priority queue: tin nhắn, video processing

### Realtime: Socket.io
- Dashboard realtime updates
- Realtime inbox/chat

---

## 3. DATABASE

### PostgreSQL (Supabase Free / Neon Free)
Tables chính:
- users, accounts, channels - thông tin kênh đã liên kết
- tiktok_videos, threads_posts - metadata content
- comments - bình luận TikTok + Threads
- messages - inbox tập trung
- followers_history - log follower theo thời gian
- analytics_cache - cache stats để dashboard hiển thị nhanh
- staff_accounts, staff_activity_log - quản lý nhân viên

### Redis (Upstash Free / local Docker)
- Cache dashboard stats (TTL 15-30 phút)
- BullMQ broker
- Session store
- Rate limiting counter

---

## 4. API INTEGRATION (quan trọng nhất)

### TikTok
```
Option A (Official - if available):
  - TikTok Developer API
  - Cần tạo app trên TikTok Developers Portal
  - Endpoints: /user/profile, /video/list, /video/query, /comment/list

Option B (Third-party - dễ hơn):
  - Apify TikTok Scraper (free tier 100 calls/tháng)
  - RapidAPI providers
  - Unofficial scrapers (tiktok-scraper npm) - RỦI RO cao

Option C (Hybrid - khuyến nghị):
  - Thử Official API trước
  - Fallback sang Apify nếu không có
```

### Threads / Instagram
```
- Meta Graph API (Instagram Basic Display + Graph API)
- Threads không có API riêng → dùng Instagram API đọc data
- Endpoints: /me, /media, /comments, /insights
- Cần Facebook Developer Account
```

### Strategy:
- Worker chạy mỗi 30 phút → gọi API → lưu vào DB
- Dashboard đọc từ DB cache → không cần gọi API khi user xem
- Giảm quota consumption, không bị rate limit

---

## 5. DEPLOYMENT (Free Tier Stack)

| Component | Service | Free Tier |
|-----------|---------|-----------|
| Frontend | Vercel | Hobby: unlimited |
| Backend | Railway.app | $5 credit/tháng (~500h) |
| Postgres DB | Supabase | 500MB + 50K MAU |
| Redis | Upstash | Free tier |
| File Storage | Cloudflare R2 | 10GB + 10M requests |
| Email | Resend | 100 emails/day |
| Monitor | Sentry | 5K errors/month |
| Uptime | UptimeRobot | 50 monitors |

---

## 6. FOLDER STRUCTURE

```
E:\SocialMediaManager-Web\
├── frontend/
│   ├── src/
│   │   ├── app/                    # Next.js App Router
│   │   │   ├── (auth)/             # Login pages
│   │   │   ├── dashboard/          # Dashboard overview
│   │   │   ├── channels/           # Quản lý accounts
│   │   │   ├── videos/             # Video management
│   │   │   ├── threads/            # Threads posts
│   │   │   ├── comments/           # Comment management
│   │   │   ├── messages/           # Unified inbox
│   │   │   ├── followers/          # Follower tracking
│   │   │   ├── reports/            # Export reports
│   │   │   └── settings/           # Staff, settings
│   │   ├── components/
│   │   │   ├── ui/                 # shadcn/ui
│   │   │   ├── charts/             # Recharts wrappers
│   │   │   ├── layout/             # Sidebar, navbar
│   │   │   └── data-table/         # Table components
│   │   ├── stores/                 # Zustand
│   │   ├── lib/                    # Utils, API client
│   │   └── types/                  # TypeScript types
│   └── package.json
│
├── backend/
│   ├── src/
│   │   ├── auth/                   # OAuth + JWT
│   │   ├── channels/               # Account management
│   │   ├── videos/                 # TikTok video data
│   │   ├── threads/                # Threads data
│   │   ├── comments/               # Comments CRUD
│   │   ├── messages/               # Unified inbox
│   │   ├── followers/              # Follower tracking
│   │   ├── analytics/              # Stats aggregation
│   │   ├── reports/                # Excel/CSV/PDF export
│   │   ├── ai/                     # AI features
│   │   ├── crawlers/               # Workers + BullMQ
│   │   ├── staff/                  # Staff management
│   │   └── main.ts
│   ├── prisma/
│   │   ├── schema.prisma
│   │   └── migrations/
│   └── package.json
│
├── docker-compose.yml              # Dev: PG + Redis
├── .env.example
├── .env
├── .gitignore
└── README.md
```

---

## 7. PREREQUISITES

- Node.js 20 LTS
- pnpm
- Docker Desktop (PG + Redis)
- VS Code + extensions

---

## 8. LƯU Ý QUAN TRỌNG

1. TikTok/Threads unofficial APIs dễ bị chặn → luôn cache data, có fallback
2. Rate limit: BE caching 15-30 phút, dashboard đọc từ cache
3. Chỉ store access_token + refresh_token, không store password
4. HTTPS bắt buộc cho OAuth flow

---

Generated: 2026-07-13
