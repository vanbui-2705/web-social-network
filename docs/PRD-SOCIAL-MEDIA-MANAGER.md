# PRD - Social Media Manager System

> Version: 1.0 | Date: 2026-07-13 | Status: Draft
> Product: Hệ thống quản lý TikTok + Threads tập trung
> Target: SME, Creator, Agency chạy nhiều kênh social

---

## 1. PRODUCT OVERVIEW

### 1.1 Vấn đề

Người dùng kinh doanh trên social media hiện phải đối mặt với:
- Quản lý TikTok + Threads trên 2 nền tảng riêng biệt, không có dashboard tập trung
- Không có insight chi tiết về video (retention curve, traffic source, demographics)
- Quản lý comment/inbox lộn xộn, reply từng cái mất thời gian
- Không có báo cáo tổng hợp đủ phân tích cho team/khách hàng
- Không track follower growth theo thời gian

### 1.2 Giải pháp

Một web app tập trung quản lý toàn bộ hoạt động TikTok + Threads:

```
[Kênh TikTok/Threads] → [Crawler] → [Database] → [Dashboard]
     ↓                                                    ↓
  (API)                                             (Báo cáo, AI)
```

### 1.3 Mục tiêu (OKR)

| Objective | Key Result |
|-----------|-----------|
| O1: Quản lý tập trung | Kết nối TikTok + Threads đa kênh, xem stats tập trung |
| O2: Tăng hiệu quả | Reply comment/inbox nhanh gấp 3x nhờ AI |
| O3: Chiến lược content | Biết video nào tốt/kém, nên post gì tiếp |
| O4: Data-driven | Báo cáo auto, xuất Excel/CSV/PDF |

### 1.4 Target Users

| Persona | Mô tả | Pain point chính |
|---------|-------|-------------------|
| Creator cá nhân | 1-2 kênh TikTok, đôi khi Threads | Không có insight chi tiết |
|內容Creator nhóm | 5-10 kênh, 2-5 người làm content | Phân quyền + báo cáo |
| Agency | Quản lý kênh khách hàng | Multi-tenant, nhiều client |

---

## 2. PRODUCT FLOW - USER JOURNEY

### 2.1 Flow tổng quan (Big Picture)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                            USER JOURNEY MAP                              │
├─────────────┬───────────────────────────────────────────────────────────┤
│   FLOW      │  STEPS                                                    │
├─────────────┼───────────────────────────────────────────────────────────┤
│   Onboard   │ 1. Truy cập app → chưa có tài khoản                       │
│             │ 2. Click "Login with TikTok"                               │
│             │ 3. OAuth redirect → TikTok authorize                       │
│             │ 4. Callback → Lưu tokens → Redirect dashboard              │
│             │ 5. (Tuỳ chọn) Connect Threads account                     │
│             │                                                           │
│  Daily       │ 1. Login → xem Dashboard tổng quan                        │
│  Work       │ 2. Xem stats ngày hôm qua                                 │
│             │ 3. Check Comments: AI suggest + reply                      │
│             │ 4. Check Inbox: AI reply + quick reply                     │
│             │ 5. Xem top video tuần → lên ý tưởng content               │
│             │ 6. Export weekly report                                    │
│             │                                                           │
│  Content     │ 1. Critic video mới: thống kê chưa đủ?                    │
│  Strategy   │ 2. Xem Retention curve → video nào giữ người xem           │
│             │ 3. Xem Traffic Source → FPY vs Search vs Profile           │
│             │ 4. Xem Demographics → đối tượng mình đang target           │
│             │ 5. Xem Top Keywords → SEO content plan                     │
│             │                                                           │
│  Team       │ 1. Owner tạo staff account                                 │
│  Manage    │ 2. Gán role: admin/manager/editor/viewer                   │
│             │ 3. Editor reply comments                                   │
│             │ 4. Manager xem báo cáo                                     │
│             │ 5. Owner xem staff activity log                            │
└─────────────┴───────────────────────────────────────────────────────────┘
```

### 2.2 OAuth Flow - Chi tiết kỹ thuật

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│ Browser  │    │ Frontend │    │   BE     │    │ TikTok   │    │ Database │
│ ( User ) │    │ (Next.js)│    │  (API)   │    │  API     │    │  (PG)    │
└────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘
     │               │               │               │               │
     │ Click "Login with TikTok"         │               │               │
     │────────────────────────────────────────────────────────────────── >│
     │               │               │               │               │
     │               │  GET /auth/tiktok/login                     │
     │               │──────────────────────────────────────────────> │
     │               │               │               │               │
     │               │  Redirect to TikTok OAuth URL                │
     │               │<──────────────────────────────────────────────│
     │               │               │               │               │
     │ Redirect to TikTok auth page       │               │               │
     │<──────────────────────────────────────────────────────────────────│
     │               │               │               │               │
     │ Authorize on TikTok                │               │               │
     │────────────────────────────────────────────────────────── >│
     │               │               │               │               │
     │               │               │  Callback dari TikTok: ?code=xxx     │
     │               │  GET /auth/tiktok/callback?code=XXX         │
     │               │<──────────────────────────────────────────────│
     │               │               │               │               │
     │               │               │  Exchange code for access_token        │
     │               │               │──────────────────────────────────>    │
     │               │               │               │               │
     │               │               │  Return: {access_token, refresh_token}│
     │               │               │<──────────────────────────────────│
     │               │               │               │               │
     │               │               │  Save: Account (platform, tokens)      │
     │               │               │──────────────────────────────────>    │
     │               │               │               │               │
     │               │  Redirect to /dashboard                  │
     │               │<──────────────────────────────────────────────│
     │ Show dashboard│               │               │               │
     │<──────────────────────────────────────────────────────────────────│
     │               │               │               │               │
```

### 2.3 Data Sync Flow - Crawler Worker

```
                        ┌──────────────┐
                        │   Celery     │
                        │    Beat      │  (Scheduler mỗi 30 phút)
                        └──────┬───────┘
                               │
                    ┌──────────▼──────────┐
                    │   fetch_stats_job    │
                    │   for all channels   │
                    └──────────┬──────────┘
                               │
                 ┌─────────────┼─────────────┐
                 │             │             │
          ┌──────▼──────┐ ┌────▼────┐ ┌─────▼─────┐
          │   TikTok    │ │Threads  │ │Follower  │
          │   Fetcher   │ │Fetcher  │ │ Sync     │
          └──────┬──────┘ └────┬────┘ └─────┬─────┘
                 │             │             │
                 ▼             ▼             ▼
          ┌──────────────────────────────────────┐
          │        Data Processors               │
          │  (Normalize API → DB models)         │
          └──────────────────┬───────────────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
         ┌────▼────┐   ┌────▼────┐   ┌─────▼─────┐
         │ Videos  │   │  Stats  │   │Analytics  │
         │  + Meta │   │  Upsert │   │  Daily    │
         └────┬────┘   └─────────┘   └─────┬─────┘
              │                             │
              └─────────────┬───────────────┘
                            │
                    ┌───────▼────────┐
                    │  PostgreSQL    │
                    └───────┬────────┘
                            │
                    ┌───────▼────────┐
                    │  Redis Cache   │  (TTL: 15-30 min)
                    │  dashboard:*   │
                    └───────┬────────┘
                            │
                    ┌───────▼────────┐
                    │   Frontend     │  (Đọc cache → instant load)
                    │   (Dashboard)  │
                    └────────────────┘
```

### 2.4 Realtime Flow

```
                     ┌─────────────────┐
                     │   Socket.io     │
                     │    Server       │
                     └────────┬────────┘
                              │
              ┌───────────────┼────────────────┐
              │               │                │
        ┌─────▼─────┐  ┌──────▼──────┐  ┌──────▼──────┐
        │  New      │  │  Inbox new  │  │  Dashboard  │
        │  Comment  │  │  message    │  │  stats push │
        └─────┬─────┘  └──────┬──────┘  └──────┬──────┘
              │               │                │
              │               └────────┬────────┘
              │                        │
     ┌────────▼────────────────────────▼───────┐
     │          Frontend Clients                │
     │  (Push update → FE nhận → auto refresh)  │
     └──────────────────────────────────────────┘
```

### 2.5 AI Flow

```
                    ┌──────────────┐
                    │  Frontend    │
                    │  (Click AI)  │
                    └──────┬───────┘
                           │  POST /api/v1/ai/comment-reply
                           │  body: { comment_id, channel_id }
                           │
                    ┌──────▼──────────────────────┐
                    │      FastAPI Backend        │
                    │                             │
                    │  1. Get comment content     │
                    │  2. Get video context       │
                    │  3. Build prompt            │
                    │  4. Call OpenAI API         │
                    └─────────────────────────────┘
                           │
                           │  OpenAI API (GPT-4o-mini)
                           │  → Trả về reply suggestions
                           │
                    ┌──────▼──────────────────────┐
                    │      Frontend               │
                    │  Hiển thị 2-3 gợi ý        │
                    │  User chọn 1 → auto fill   │
                    └─────────────────────────────┘
```

---

## 3. FEATURE SPECS - CHI TIẾT TỪNG MODULE

### 3.1 Dashboard

```
┌─────────────────────────────────────────────────────────────┐
│  DASHBOARD                                                  │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Header: Channel Switcher [Dropdown] | Today | 30D   │   │
│  │ Platform: [TikTok] [Threads] [All]                   │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐  │
│  │Views │ │Likes │ │Share │ │Save  │ │F New │ │Msg   │  │
│  │ 45K  │ │ 3.2K │ │ 890  │ │1.2K  │ │ +285 │ │  156 │  │
│  │ ↑12% │ │ ↑8%  │ │ ↓3%  │ │ ↑15% │ │ ↑42% │ │ ↑22% │  │
│  └──────┘ └──────┘ └──────┘ └──────┘ └──────┘ └──────┘  │
│                                                             │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │   Views + Likes  │  │  Engagement      │                │
│  │   Trend Line     │  │  Breakdown Pie   │                │
│  │   Chart ─────────│  │  Chart ──────────│                │
│  │   (day/week/mo)  │  │  (likes/cmt/sh)  │                │
│  └──────────────────┘  └──────────────────┘                │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Follower Growth (Area Chart with gradient fill)     │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌──── Top Performing Videos ────┐ ┌── Needs Improvement┐  │
│  │ 1. Video A - 125K views      │ │ 1. Video X - 2K vw  │  │
│  │ 2. Video B - 89K views       │ │ 2. Video Y - 1.5K   │  │
│  │ 3. Video C - 67K views       │ │ 3. Video Z - 800    │  │
│  └──────────────────────────────┘ └─────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 Videos Page

```
┌──────────────────────────────────────────────────────────────┐
│  VIDEOS                                                       │
│                                                               │
│  [Search videos...        ] [Filter: Date ▾] [Export PDF]    │
│                                                               │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ ☐ │ Thumbnail │ Title     │ Date    │ Views  │ Likes   │  │
│  │   │           │           │         │        │         │  │
│  │ ☐ │ [img]     │ Cách tạo   │ 10/07   │ 125K   │ 8.2K    │  │
│  │ ☐ │ [img]     │ Review    │ 08/07   │ 89K    │ 5.1K    │  │
│  │ ☐ │ [img]     │ Tips X     │ 05/07   │ 67K    │ 4.3K    │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                               │
│  1 2 3 ... 45                                               │
└──────────────────────────────────────────────────────────────┘

When click on a video → Video Detail Page:

┌──────────────────────────────────────────────────────────────┐
│  VIDEO DETAIL                                                 │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  [Thumbnail]  Title: Cách tạo content...                │  │
│  │               Published: 10/07/2026 | Duration: 0:45    │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                               │
│  PERFORMANCE STATS                                             │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐               │
│  │Views │ │Likes │ │Share │ │Save  │ │ Cmts │               │
│  │ 45K  │ │ 3.2K │ │ 890  │ │1.2K  │ │ 456   │               │
│  └──────┘ └──────┘ └──────┘ └──────┘ └──────┘               │
│                                                               │
│  ┌── Retention Curve ──────────────┐                           │
│  │     ╱╲                           │                           │
│  │    ╱  ╲     ╱╲                  │    "Drop at 3s = hook   │
│  │   ╱    ╲   ╱  ╲   ╱╲           │     needs improvement"   │
│  │  ╱      ╲ ╱    ╲ ╱  ╲          │                           │
│  │ ╱        ╳      ╳    ╲         │                           │
│  │0    5s    10s    15s   20s   30s│                           │
│  └─────────────────────────────────┘                           │
│                                                               │
│  TRAFFIC SOURCE                                               │
│  ┌──── Doughnut Chart ────┐                                   │
│  │    ╭──────╮            │                                   │
│  │   │  FYP  │  45%       │  "Main traffic từ For You Page"  │
│  │   │ Search│  25%       │                                   │
│  │   │Profile│  15%       │                                   │
│  │   │ Other │  15%       │                                   │
│  │    ╰──────╯            │                                   │
│  └────────────────────────┘                                   │
│                                                               │
│  AUDIENCE                                                     │
│  ┌──── Gender ────┐  ┌──── Age ──────┐  ┌──── Country ──┐   │
│  │  ♀ 55%        │  │  18-24: 40%  │  │  🇻🇳 VN: 60% │   │
│  │  ♂ 42%        │  │  25-34: 30%  │  │  🇺🇸 US: 20% │   │
│  │  Other: 3%    │  │  35+: 30%    │  │  Other: 20%  │   │
│  └───────────────┘  └──────────────┘  └──────────────┘   │
│                                                               │
│  TOP KEYWORDS                                                 │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ 1. "cách làm content"    │ 32% │ ████████████░░░░░░░   │  │
│  │ 2. "review sản phẩm"     │ 18% │ ████████░░░░░░░░░░░   │  │
│  │ 3. "tips TikTok"         │ 12% │ ██████░░░░░░░░░░░░░   │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

### 3.3 Comments Page

```
┌────────────────────────────────────────────────────────────────┐
│  COMMENTS                                    [AI Auto-Reply: ON] │
│                                                                │
│  [All] [Unreplied (23)] [Spam (5)]                            │
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  @user1  │  "Video hay quá, làm thêm đi!" │  TikTok │ ✓ │ │
│  │  [avatar]│                                   │ 2h ago │   │ │
│  │          │  ┌─ AI Suggest (3 replies) ──────────────┐   │ │
│  │          │  │ 1. "Cảm ơn bạn! Video mới đang làm 🎬"│   │ │
│  │          │  │ 2. "Thanks! Follow để xem thêm nha 🙌"│   │ │
│  │          │  │ 3. "Ôi hay quá! Auto lên link bio 💙"│   │ │
│  │          │  └──────────────────────────────────────┘   │ │
│  │          │  [📝 Write reply...] [🤖 AI] [🗑 Delete]    │ │
│  ├──────────┴───────────────────────────────────────────  │ │
│  │  @user2  │  "Sao không thấy video mới?"    │  TikTok │ ✗ │ │
│  │  [avatar]│                                   │ 5h ago │   │ │
│  │          │  ┌─ AI Suggest ───────────────────────┐     │ │
│  │          │  │ 1. "Đang edit rồi, ra sớm thôi! ⏳"│     │ │
│  │          │  │ 2. "Để tối nay nhé, đừng bỏ lỡ! 😉"│     │ │
│  │          │  └────────────────────────────────────┘     │ │
│  │          │  [📝 Write reply...] [🤖 AI] [🗑 Delete]    │ │
│  ├──────────┴───────────────────────────────────────────  │ │
│  │  @spam1  │  "Mua followers giá rẻ..."    │  TikTok │ ⚠ │ │
│  │  [avatar]│  ─── AI: SPAM detected ───    │ 1d ago │     │ │
│  │          │  [🗑 Delete] [⚠ Mark Spam]                     │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  ☐ Select All  │  [Bulk Reply Selected] [Delete Selected]      │
└────────────────────────────────────────────────────────────────┘
```

### 3.4 Inbox / Messages Page

```
┌────────────────────────────────────────────────────────────────┐
│  INBOX                                    Unread: 23            │
│                                                                │
│  ┌── Conversations ──────────┐  ┌── Chat Detail ──────────┐  │
│  │                            │  │                          │  │
│  │ 👤 @nguyenvanA    "Cho    │  │ @nguyenvanA      [TikTok]│  │
│  │    hỏi giá..."    2h ago  │  │                        │  │
│  │    🔴 unread              │  │ ┌──────────────────────┐ │  │
│  │                            │  │ │ @me: Hi bạn! 😊      │ │  │
│  │ 👤 @tran_thib    "Ship   │  │ │ @them: Cho hỏi giá  │ │  │
│  │    cod..."     5h ago     │  │ │       sp ao?         │ │  │
│  │                            │  │ │ @me: Giá là 199k...  │ │  │
│  │ 👤 @hieu.pro    "Done    │  │ │ @them: Có ship k?    │ │  │
│  │    roi"        1d ago     │  │ └──────────────────────┘ │  │
│  │                            │  │                          │  │
│  │ 👤 @mai_nguyen   "Hello"  │  │ 💬 Type a message...     │  │
│  │                            │  │ [📎 Upload] [💬 Send]    │  │
│  │ ──────────────────(+)      │  │                          │  │
│  │ (+ More conversations)     │  │ 🤖 AI Assistant ──────── │  │
│  │                            │  │ "Gợi ý: Chào bạn,      │  │
│  │                            │  │  sp là 199k, freeship  │  │
│  │                            │  │  HN trong 2 ngày! 🚚"  │  │
│  │                            │  │ [Dùng] [Bỏ qua]         │  │
│  └────────────────────────────┘  └──────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
```

### 3.5 AI Features

```
┌─────────────────────────────────────────────────────────────────────────┐
│  AI ASSISTANT SETTINGS                                                  │
│                                                                         │
│  ┌─ General ──┐  ┌── Comment AI ──┐  ┌── Inbox AI ──┐                │
│  │ ● AI ON    │  │ Model: GPT-4o │  │ Model: GPT-4o│               │
│  │ Daily: 45  │  │ Tone: Friendly│  │ Tone: Sales  │               │
│  │ Cost: $0.02│  │ Lang: Vi      │  │ Lang: Vi     │               │
│  └────────────┘  └────────────────┘  └──────────────┘                │
│                                                                         │
│  ┌─ AI Usage Today ──────────────────────────────────────────────┐    │
│  │  Comment replies: 23 calls │ $0.0023                          │    │
│  │  Inbox replies: 12 calls  │ $0.0012                            │    │
│  │  Spam filter: 45 calls    │ $0.0000                            │    │
│  │  Lead score: 8 calls      │ $0.0008                            │    │
│  │  ──────────────────────────────────                           │    │
│  │  Total today: 88 calls │ $0.0043                              │    │
│  │  This month: $0.12 / $5.00 budget                              │    │
│  └────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│  SPAM FILTER SETTINGS                                                    │
│  ☑ Auto-detect spam (confidence > 80%)                                  │
│  ☑ Auto-delete spam                                                     │
│  ☑ Only flag (not auto-delete)                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.6 Followers

```
┌────────────────────────────────────────────────────────────────┐
│  FOLLOWERS                                                     │
│                                                                │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                       │
│  │ Total    │ │ New (7d) │ │ Lost (7d)│                        │
│  │  45.2K   │ │  +1,230  │ │   -180   │                        │
│  │  ↑5.2%   │ │  ▲ +12%  │ │  ▼ -3%  │                        │
│  └──────────┘ └──────────┘ └──────────┘                       │
│                                                                │
│  Follower Growth (Area Chart)                                  │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │    ╱╲                                                     │  │
│  │   ╱  ╲     ╱╲                                            │  │
│  │  ╱    ╲   ╱  ╲  ╱╲   ╱╲                                 │  │
│  │ ╱      ╲ ╱    ╲╱  ╲ ╱  ╲  ╱╲                           │  │
│  │0      7d    14d    21d     30d                            │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                │
│  ┌── Top Followers (New) ──────────────────────────────────┐  │
│  │ @tiktokstar_01 │ @content_creator_vn │ @user_abc       │  │
│  │ @fashion_vn    │ @foodie_danang     │ @tech_reviewer   │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                │
│  ┌── Unfollowed Recently ──────────────────────────────────┐  │
│  │ @old_fan_1 (unfollowed 1d ago)                          │  │
│  │ @random_user (unfollowed 2d ago)                        │  │
│  └─────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
```

---

## 4. INFORMATION ARCHITECTURE

### 4.1 Site Map

```
App
├── (Auth)
│   ├── /login
│   └── /callback (OAuth redirect)
│
├── /dashboard
│   └── Stats tổng quan + charts realtime
│
├── /channels
│   ├── / → List channels
│   ├── /new → Add channel
│   └── /[id]/switch → Switch active
│
├── /videos
│   ├── / → Video list (pagination, filter, search)
│   └── /[id] → Video detail (stats, retention, traffic, audience)
│
├── /threads
│   ├── / → Posts list
│   └── /[id] → Post detail + stats
│
├── /comments
│   └── / → Unified comments (TikTok + Threads) + AI reply
│
├── /messages
│   └── / → Unified inbox (TikTok + Threads) + AI reply
│
├── /followers
│   └── / → Follower overview + growth chart + list
│
├── /reports
│   ├── / → Report builder + job list + download
│   └── /[id] → Report detail
│
└── /settings
    ├── /staff → Staff management + activity log
    ├── /ai → AI configuration + usage tracking
    └── /account → User profile + connected accounts
```

### 4.2 Navigation Structure

```
Sidebar Navigation
├── 🏠 Dashboard
├── 📱 Channels
├── 🎬 Videos
├── 🧵 Threads
├── 💬 Comments
├── 📩 Messages
├── 👥 Followers
├── 📊 Reports
└── ⚙️ Settings
    ├── Staff
    ├── AI Configuration
    └── Account
```

---

## 5. NON-FUNCTIONAL REQUIREMENTS

### 5.1 Performance

| Metric | Target |
|--------|--------|
| Dashboard load time | < 2s (from cache) |
| API response time (p95) | < 500ms |
| Video list load (100 items) | < 1s |
| Real-time update latency | < 3s |
| Concurrent users | 100-500 |

### 5.2 Security

| Requirement | Implementation |
|-------------|---------------|
| Auth | OAuth 2.0 (TikTok + Instagram) + JWT |
| Token storage | HttpOnly cookies (FE) + encrypted (DB) |
| Password | bcrypt hashing (staff accounts) |
| Rate limiting | 100 req/min per user (per IP) |
| CORS | Strict origin whitelist |
| HTTPS | Required (enforce redirect HTTP → HTTPS) |
| Data encryption | TLS in transit, at-rest via PG |

### 5.3 Availability

| Target | Approach |
|--------|----------|
| Uptime | 99.5% |
| Backup | Railway/Supabase automated daily backup |
| Monitoring | Sentry (errors) + UptimeRobot (uptime) |

### 5.4 Data Retention

| Data | Retention |
|------|-----------|
| Video stats history | Forever (for trend analysis) |
| Comments | 90 days |
| Messages | 90 days |
| Analytics cache | 30 days |
| Staff activity logs | 1 year |

---

## 6. DATA FLOW DIAGRAM (Chi tiết)

### 6.1 Dashboard Load Flow

```
1. User mở /dashboard
   ↓
2. FE gọi GET /api/v1/analytics/dashboard?channel=X&range=30d
   ↓
3. BE check Redis: key "dashboard:X:30d" → CACHE HIT → return ngay (15ms)
   ↓
4. FE nhận data → update Zustand store → render charts + cards
   ↓
5. FE connect Socket.io → channel "dashboard:X"
   ↓
6. Mỗi khi BE worker sync xong → push Redis → Socket push new data
   ↓
7. FE nhận push → update store → re-render (hot reload mà không refresh)
```

### 6.2 User Sync Data Flow (End-to-End)

```
User connects TikTok account
   ↓
1. OAuth flow: User approve → BE gets access_token + refresh_token
   ↓
2. BE saves → Account table {platform: tiktok, tokens: xxx}
   ↓
3. BE triggers immediate fetch: GET /api/v1/channels/{id}/sync
   ↓
4. Background worker:
   a. get_user_info() → save Channel
   b. get_videos()      → save Video + VideoStats + VideoAudience + ...
   c. get_comments()    → save Comment
   d. get_followers()   → save Follower
   ↓
5. All data written to PostgreSQL
   ↓
6. AnalyticsDaily computed from raw data
   ↓
7. Redis cache populated → "dashboard:sync_complete" pushed via Socket
   ↓
8. FE dashboard auto-refreshes with new data
```

### 6.3 Comment Reply Flow

```
User click "Reply" on a comment
   ↓
1. User writes text → OR clicks "AI Suggest"
   ↓
2a. (Manual) User types → click Send
2b. (AI) BE calls OpenAI → returns 2-3 suggestions → user picks 1
   ↓
3. POST /api/v1/comments/{id}/reply { content, is_ai: true/false }
   ↓
4. BE validates JWT + permission (editor role can reply)
   ↓
5. BE saves to CommentReply table
   ↓
6. BE calls TikTok/Threads API to post reply
   ↓
7. BE logs StaffActivityLog { action: "reply_comment" }
   ↓
8. Socket push: "comment:updated" → FE updates comment status
```

### 6.4 Report Generation Flow

```
User click "Export Report"
   ↓
1. FE: POST /api/v1/reports/generate { type, format, date_range }
   ↓
2. BE: Creates ReportJob { status: "pending" } → return job_id
   ↓
3. Background worker picks up job
   ↓
4. Worker queries DB: WHERE date BETWEEN start AND end
   ↓
5a. (Excel) openpyxl: create .xlsx với sheets + styling
5b. (CSV)   pandas:  DataFrame → .csv
5c. (PDF)   reportlab: layout → .pdf
   ↓
6. Upload file → Cloudflare R2 → get public URL
   ↓
7. Update ReportJob { status: "completed", file_url: "..." }
   ↓
8. FE polls GET /api/v1/reports/{job_id}/status every 2s
   ↓
9. When status = "completed" → show download button → click → download
```

---

## 7. SCREEN FLOWS (Wireframe Flow)

```
┌─────────────────────────────────────────────────────────────────┐
│  APP ENTRY                                                      │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  Login Screen                                              │ │
│  │  ┌──────────────────────────────────────────────────────┐ │ │
│  │  │                                                     │ │ │
│  │  │         [Logo] Social Media Manager                │ │ │
│  │  │                                                     │ │ │
│  │  │   "Quản lý TikTok & Threads tập trung"             │ │ │
│  │  │                                                     │ │ │
│  │  │   ┌───────────────┐  ┌───────────────┐             │ │ │
│  │  │   │  🎵 TikTok    │  │  🧵 Threads   │             │ │ │
│  │  │   │   Login       │  │   Login       │             │ │ │
│  │  │   └───────────────┘  └───────────────┘             │ │ │
│  │  │                                                     │ │ │
│  │  │   ──── Staff Login ────                             │ │ │
│  │  │   Email: [          ]                                │ │ │
│  │  │   Pass:  [          ]                                │ │ │
│  │  │   [          Login ▸]                               │ │ │
│  │  │                                                     │ │ │
│  │  └──────────────────────────────────────────────────────┘ │ │
│  └───────────────────────────────────────────────────────────┘ │
└──────────────────────────┬──────────────────────────────────────┘
                           │  After login
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  MAIN APP LAYOUT                                                 │
│                                                                 │
│  ┌──────────┐ ┌────────────────────────────────────────────┐  │
│  │          │ │ Navbar: [Logo] [Email] [Avatar] [Logout]   │  │
│  │ SIDEBAR  │ ├────────────────────────────────────────────┤  │
│  │          │ │                                            │  │
│  │ 🏠 Dash  │ │         MAIN CONTENT AREA                  │  │
│  │ 📱 Chan  │ │         (đổi theo route)                   │  │
│  │ 🎬 Vid   │ │                                            │  │
│  │ 🧵 Thr   │ │                                            │  │
│  │ 💬 Cmt   │ │                                            │  │
│  │ 📩 Msg   │ │                                            │  │
│  │ 👥 Fol   │ │                                            │  │
│  │ 📊 Rep   │ │                                            │  │
│  │ ⚙️ Set   │ │                                            │  │
│  │          │ │                                            │  │
│  └──────────┘ └────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 8. MVP SCOPE vs FULL SCOPE

### 8.1 MVP (Phase 0-4: 4 tuần)

| Module | Features |
|--------|----------|
| Auth | TikTok OAuth login + token management |
| Channels | Connect + list + switch channels |
| Dashboard | Stats overview + time range filter + basic charts |
| Videos | List + detail page + basic stats |
| Data Pipeline | TikTok crawler + cache + auto refresh |

### 8.2 Full Product (Phase 5-10: 4 tuần thêm)

| Module | Features |
|--------|----------|
| Threads | Full Threads integration + stats |
| Comments | Unified comments + AI reply + bulk reply |
| Messages | Unified inbox + realtime + AI reply |
| Followers | Growth tracking + list + demographics |
| Reports | Excel/CSV/PDF export |
| AI | Spam filter + lead classification + settings |
| Staff | Full RBAC + activity log |
| Polish | Mobile responsive + error states + tests |

### 8.3 Out of Scope (v1.0)

| Feature | Why Out | When Consider |
|---------|---------|---------------|
| Post scheduling | TikTok/Threads không có official API để post | v1.5 (dùng Apify) |
| Content creation | Nặng, không phải focus | v2.0 |
| Multi-tenant | < 100 users, single-tenant đủ | v2.0 when >100 orgs |
| Instagram feed | Ngoài scope TikTok+Threads | separate product |
| Analytics competitor | Không có data | future |
| Mobile app | Web app responsive đủ | v1.5 |
| White-label | Không cần | future |

---

## 9. SUCCESS METRICS

| Category | Metric | Target |
|----------|--------|--------|
| Product | Channels connected | 50+ within 1 month of launch |
| Product | Videos tracked | 1,000+ |
| Engagement | Daily active users | 80% of registered users |
| Performance | Dashboard load | < 2s 95th percentile |
| AI | AI reply adoption | 60% of replies use AI suggest |
| Business | User retention (D30) | > 70% |

---

## 10. OPEN QUESTIONS

- [ ] TikTok Developer API có available không? Có cần sử dụng unofficial scraper không?
- [ ] Threads data có đầy đủ qua Instagram Graph API không?
- [ ] Vércel/Railway free tier có đủ cho lượng user không?
- [ ] AI cost estimate thực tế sau khi run 1 tháng?
- [ ] OAuth TikTok approval thời gian bao lâu?

---

Generated: 2026-07-13 | v1.0 Draft
