# Social Media Manager - ER Diagram & Use Cases

## Danh sách Use Case theo module

---

### UC-01: Đăng nhập & Quản lý tài khoản

| ID | Use Case | Mô tả |
|----|----------|-------|
| UC-01.1 | Đăng nhập TikTok OAuth | User đăng nhập qua TikTok, nhận access_token + refresh_token |
| UC-01.2 | Đăng nhập Threads OAuth | User đăng nhập qua Instagram/Threads OAuth |
| UC-01.3 | Liên kết nhiều tài khoản | Gắn nhiều TikTok/Threads accounts vào 1 user |
| UC-01.4 | Chuyển đổi kênh | User chọn kênh đang làm việc (active channel) |
| UC-01.5 | Thêm/xóa kênh | CRUD kênh đã liên kết |
| UC-01.6 | Phân quyền nhân viên | Tạo staff account với role (admin, manager, editor, viewer) |
| UC-01.7 | Xem nhật ký nhân viên | Xem lịch sử hoạt động của từng staff |

---

### UC-02: Dashboard tổng quan

| ID | Use Case | Mô tả |
|----|----------|-------|
| UC-02.1 | Xem tổng quan kênh | Dashboard hiển thị stats realtime (view, like, follower...) |
| UC-02.2 | Biểu đồ theo thời gian | Filter: ngày / tuần / tháng / năm |
| UC-02.3 | Chuyển kênh dashboard | Dashboard cập nhật khi chọn kênh khác |

---

### UC-03: Quản lý Video TikTok

| ID | Use Case | Mô tả |
|----|----------|-------|
| UC-03.1 | Danh sách video | Xem toàn bộ video, sort/filter/search |
| UC-03.2 | Xem chi tiết video | Thumbnail, tiêu đề, thống kê đầy đủ |
| UC-03.3 | Xem retention curve | Biểu đồ giữ chân người xem từng điểm video |
| UC-03.4 | Xem thống kê video | Lượt xem, like, comment, share, save, reach, impression... |
| UC-03.5 | Xem nguồn traffic | For You, Search, Profile, Following, Hashtag, Sound |
| UC-03.6 | Xem demographics | Giới tính, độ tuổi, quốc gia, thành phố |
| UC-03.7 | Xem top keyword | Từ khóa người dùng tìm + % phân bố |
| UC-03.8 | Xếp hạng video | Video tốt / kém nhất, top tuần, top tháng |

---

### UC-04: Quản lý bài đăng Threads

| ID | Use Case | Mô tả |
|----|----------|-------|
| UC-04.1 | Danh sách bài đăng | Threads posts: nội dung, ảnh, video, ngày đăng |
| UC-04.2 | Thống kê bài đăng | View, Like, Reply, Quote, Repost, Share, Click profile |
| UC-04.3 | Nguồn traffic | Home, Profile, Search |

---

### UC-05: Quản lý bình luận

| ID | Use Case | Mô tả |
|----|----------|-------|
| UC-05.1 | Xem tất cả comment | Danh sách comment từ TikTok + Threads |
| UC-05.2 | Trả lời comment | Reply 1 comment |
| UC-05.3 | Trả lời hàng loạt | Bulk reply nhiều comments |
| UC-05.4 | Xóa comment | Xóa comment khỏi platform |

---

### UC-06: Quản lý tin nhắn (Inbox)

| ID | Use Case | Mô tả |
|----|----------|-------|
| UC-06.1 | Xem inbox tập trung | Gộp tin nhắn TikTok + Threads vào 1 màn hình |
| UC-06.2 | Đọc tin nhắn | Mark as read |
| UC-06.3 | Trả lời tin nhắn | Reply text |
| UC-06.4 | Trả lời nhanh | Template reply |
| UC-06.5 | Gửi đa media | Gửi ảnh, video, file |

---

### UC-07: Quản lý Follower

| ID | Use Case | Mô tả |
|----|----------|-------|
| UC-07.1 | Xem tổng quan follower | Tổng, mới, mất theo thời gian |
| UC-07.2 | Danh sách follower | Username, avatar, ngày follow |
| UC-07.3 | Biểu đồ tăng trưởng | Follower growth chart theo ngày/tuần/tháng |

---

### UC-08: Lọc theo thời gian

| ID | Use Case | Mô tả |
|----|----------|-------|
| UC-08.1 | Filter hôm nay / hôm qua | Tự động tính range |
| UC-08.2 | Filter 7 ngày / 30 ngày | Rolling window |
| UC-08.3 | Filter tháng này / tháng trước | Calendar-based |
| UC-08.4 | Filter custom | Từ ngày → đến ngày |

---

### UC-09: Báo cáo & Xuất

| ID | Use Case | Mô tả |
|----|----------|-------|
| UC-09.1 | Báo cáo theo kênh | Stats tổng hợp 1 kênh |
| UC-09.2 | Báo cáo theo video | Stats từng video |
| UC-09.3 | Báo cáo Threads | Stats bài đăng |
| UC-09.4 | Xuất Excel | .xlsx format |
| UC-09.5 | Xuất CSV | .csv format |
| UC-09.6 | Xuất PDF | .pdf format |

---

### UC-10: AI hỗ trợ

| ID | Use Case | Mô tả |
|----|----------|-------|
| UC-10.1 | AI trả lời comment | Auto-generate reply cho comment |
| UC-10.2 | AI trả lời inbox | Auto-reply tin nhắn |
| UC-10.3 | AI gợi ý câu trả lời | Suggest replies cho staff chọn |
| UC-10.4 | AI lọc spam | Phát hiện và đánh dấu spam |
| UC-10.5 | AI phân loại KH | Classify khách hàng tiềm năng |
| UC-10.6 | AI tóm tắt hội thoại | Tóm tắt ngữ cảnh chat |
| UC-10.7 | AI đánh giá lead score | Điểm tiềm năng cho mỗi người dùng |

---

## ER Diagram (Mermaid)

```mermaid
erDiagram
    %% =============================================
    %% CORE: User & Account Management
    %% =============================================

    USER ||--o{ ACCOUNT : "owns"
    USER ||--o{ CHANNEL : "creates"
    USER ||--o{ STAFF : "employs"
    USER ||--o{ REPORT_JOB : "creates"

    ACCOUNT ||--o{ CHANNEL : "has"
    CHANNEL ||--o{ VIDEO : "publishes"
    CHANNEL ||--o{ THREAD_POST : "publishes"
    CHANNEL ||--o{ COMMENT : "receives"
    CHANNEL ||--o{ MESSAGE : "receives"
    CHANNEL ||--o{ FOLLOWER : "has"
    CHANNEL ||--o{ ANALYTICS_DAILY : "tracks"
    CHANNEL ||--o{ VIDEO_STATS : "has"
    CHANNEL ||--o{ THREAD_STATS : "has"

    %% =============================================
    %% STAFF MANAGEMENT
    %% =============================================

    STAFF }o--|| USER : "belongs_to"
    STAFF ||--o{ STAFF_ACTIVITY_LOG : "generates"

    %% =============================================
    %% TIKTOK: Video & Stats
    %% =============================================

    VIDEO ||--o{ VIDEO_STATS : "has"
    VIDEO ||--o{ VIDEO_AUDIENCE : "has"
    VIDEO ||--o{ VIDEO_TRAFFIC_SOURCE : "has"
    VIDEO ||--o{ VIDEO_RETENTION : "has"
    VIDEO ||--o{ VIDEO_KEYWORD : "has"
    VIDEO ||--|| COMMENT : "has_many"

    VIDEO_STATS {
        int id PK
        string video_id FK
        string metric_name
        int metric_value
        datetime recorded_at
    }

    %% =============================================
    %% THREADS: Posts & Stats
    %% =============================================

    THREAD_POST ||--o{ THREAD_STATS : "has"
    THREAD_POST ||--o{ COMMENT : "has_many"

    THREAD_STATS {
        int id PK
        string post_id FK
        string metric_name
        int metric_value
        datetime recorded_at
    }

    %% =============================================
    %% COMMENTS (TikTok + Threads)
    %% =============================================

    COMMENT ||--o{ COMMENT_REPLY : "has_replies"
    COMMENT }o--|| CHANNEL : "belongs_to"

    COMMENT_REPLY {
        int id PK
        int comment_id FK
        string content
        boolean is_ai_generated
        datetime created_at
    }

    %% =============================================
    %% MESSAGES (Unified Inbox)
    %% =============================================

    MESSAGE ||--o{ MESSAGE_REPLY : "has_replies"
    MESSAGE }o--|| CHANNEL : "belongs_to"
    MESSAGE }o--o| USER : "assigned_to"

    MESSAGE_REPLY {
        int id PK
        int message_id FK
        string content
        string media_url
        boolean is_ai_generated
        datetime created_at
    }

    %% =============================================
    %% FOLLOWERS
    %% =============================================

    FOLLOWER ||--o{ FOLLOWER_SNAPSHOT : "tracked_as"

    FOLLOWER_SNAPSHOT {
        int id PK
        int channel_id FK
        date snapshot_date
        int total_count
        int new_count
        int lost_count
    }

    %% =============================================
    %% ANALYTICS CACHE (pre-aggregated)
    %% =============================================

    ANALYTICS_DAILY {
        int id PK
        int channel_id FK
        date date
        string platform "tiktok | threads"
        jsonb metrics
        datetime created_at
    }

    %% =============================================
    %% AI & REPORTS
    %% =============================================

    COMMENT ||--o{ AI_CLASSIFICATION : "classified_by"
    MESSAGE ||--o{ AI_CLASSIFICATION : "classified_by"

    AI_CLASSIFICATION {
        int id PK
        int content_id FK
        string content_type "comment | message"
        string classification "spam | customer | lead | question"
        float lead_score
        string summary
        datetime classified_at
    }

    REPORT_JOB ||--o{ REPORT_FILE : "produces"

    REPORT_FILE {
        int id PK
        int job_id FK
        string file_url
        string file_type "xlsx | csv | pdf"
        int file_size
        datetime generated_at
    }

    %% =============================================
    %% RAW ENTITIES (details)
    %% =============================================

    USER {
        int id PK
        string email
        string password_hash
        string name
        string avatar_url
        string role "owner | admin | staff"
        datetime created_at
        datetime updated_at
    }

    ACCOUNT {
        int id PK
        int user_id FK
        string platform "tiktok | threads"
        string platform_user_id
        string platform_username
        string access_token
        string refresh_token
        datetime token_expires_at
        datetime connected_at
        datetime disconnected_at
    }

    CHANNEL {
        int id PK
        int user_id FK
        int account_id FK
        string name
        string platform "tiktok | threads"
        string platform_channel_id
        string avatar_url
        string status "active | paused | error"
        datetime last_synced_at
        datetime created_at
    }

    VIDEO {
        int id PK
        int channel_id FK
        string platform_video_id
        string title
        string description
        string thumbnail_url
        string video_url
        int duration_seconds
        datetime published_at
        datetime last_updated_at
    }

    VIDEO_AUDIENCE {
        int id PK
        int video_id FK
        string gender
        string age_group
        string country
        string city
        int percentage
    }

    VIDEO_TRAFFIC_SOURCE {
        int id PK
        int video_id FK
        string source "fyp | search | profile | following | hashtag | sound | other"
        int views
        int percentage
    }

    VIDEO_RETENTION {
        int id PK
        int video_id FK
        int time_point_seconds
        int viewers_at_point
        float percentage_remaining
    }

    VIDEO_KEYWORD {
        int id PK
        int video_id FK
        string keyword
        int search_count
        float percentage
    }

    THREAD_POST {
        int id PK
        int channel_id FK
        string platform_post_id
        string content
        string[] media_urls
        datetime published_at
        datetime last_updated_at
    }

    COMMENT {
        int id PK
        int channel_id FK
        int? video_id FK
        int? thread_post_id FK
        string platform_comment_id
        string content
        string author_username
        string author_avatar
        string platform "tiktok | threads"
        boolean is_replied
        datetime commented_at
    }

    MESSAGE {
        int id PK
        int channel_id FK
        string platform_message_id
        string sender_username
        string sender_avatar
        string content
        string platform "tiktok | threads"
        string status "unread | read | replied"
        datetime received_at
    }

    FOLLOWER {
        int id PK
        int channel_id FK
        string platform_follower_id
        string username
        string avatar_url
        datetime followed_at
        datetime unfollowed_at
        boolean is_active
    }

    STAFF {
        int id PK
        int user_id FK
        int owner_id FK
        string email
        string password_hash
        string name
        string role "admin | manager | editor | viewer"
        string[] permissions
        boolean is_active
        datetime last_login_at
        datetime created_at
    }

    STAFF_ACTIVITY_LOG {
        int id PK
        int staff_id FK
        string action "login | logout | create | update | delete | export | reply_comment | reply_message"
        string target_type "video | thread | comment | message | report | channel"
        int? target_id
        jsonb details
        string ip_address
        datetime created_at
    }

    REPORT_JOB {
        int id PK
        int user_id FK
        int? channel_id FK
        string report_type "channel | video | threads"
        string format "xlsx | csv | pdf"
        string date_range_start
        string date_range_end
        string status "pending | processing | completed | failed"
        datetime created_at
        datetime completed_at
    }
```

---

## Prisma Schema

```prisma
// schema.prisma

generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

// ==========================================
// CORE: User & Authentication
// ==========================================

model User {
  id            Int      @id @default(autoincrement())
  email         String   @unique
  passwordHash  String   @map("password_hash")
  name          String
  avatarUrl     String?  @map("avatar_url")
  role          String   @default("owner") // owner | admin | staff
  createdAt     DateTime @default(now()) @map("created_at")
  updatedAt     DateTime @updatedAt @map("updated_at")

  // Relations
  accounts      Account[]
  channels      Channel[]
  staffMembers  Staff[]  @relation("StaffOwner")
  reportJobs    ReportJob[]

  @@map("users")
}

model Account {
  id                Int      @id @default(autoincrement())
  userId            Int      @map("user_id")
  platform          String   // tiktok | threads
  platformUserId    String   @map("platform_user_id")
  platformUsername  String   @map("platform_username")
  accessToken       String   @map("access_token")
  refreshToken      String   @map("refresh_token")
  tokenExpiresAt    DateTime? @map("token_expires_at")
  connectedAt       DateTime @default(now()) @map("connected_at")
  disconnectedAt    DateTime? @map("disconnected_at")

  // Relations
  user      User      @relation(fields: [userId], references: [id], onDelete: Cascade)
  channels  Channel[]

  @@unique([userId, platform, platformUserId])
  @@map("accounts")
}

model Channel {
  id             Int      @id @default(autoincrement())
  userId         Int      @map("user_id")
  accountId      Int      @map("account_id")
  name           String
  platform       String   // tiktok | threads
  platformId     String   @map("platform_channel_id")
  avatarUrl      String?  @map("avatar_url")
  status         String   @default("active") // active | paused | error
  lastSyncedAt   DateTime? @map("last_synced_at")
  createdAt      DateTime @default(now()) @map("created_at")

  // Relations
  user         User           @relation(fields: [userId], references: [id], onDelete: Cascade)
  account      Account        @relation(fields: [accountId], references: [id], onDelete: Cascade)
  videos       Video[]
  threadPosts  ThreadPost[]
  comments     Comment[]
  messages     Message[]
  followers    Follower[]
  statsDaily   AnalyticsDaily[]
  videoStats   VideoStats[]
  threadStats  ThreadStats[]
  followerSnapshots FollowerSnapshot[]

  @@unique([accountId, platform, platformId])
  @@map("channels")
}

// ==========================================
// TIKTOK: Videos & Detailed Stats
// ==========================================

model Video {
  id              Int      @id @default(autoincrement())
  channelId       Int      @map("channel_id")
  platformVideoId String   @unique @map("platform_video_id")
  title           String?
  description     String?  @db.Text
  thumbnailUrl    String?  @map("thumbnail_url")
  videoUrl        String?  @map("video_url")
  durationSeconds Int?     @map("duration_seconds")
  publishedAt     DateTime? @map("published_at")
  lastUpdatedAt   DateTime @default(now()) @updatedAt @map("last_updated_at")

  // Relations
  channel          Channel              @relation(fields: [channelId], references: [id], onDelete: Cascade)
  stats            VideoStats[]
  audience         VideoAudience[]
  trafficSources   VideoTrafficSource[]
  retention        VideoRetention[]
  keywords         VideoKeyword[]
  comments         Comment[]

  @@map("videos")
}

model VideoStats {
  id         Int      @id @default(autoincrement())
  videoId    Int      @map("video_id")
  metricName String   @map("metric_name") // view_count | like_count | comment_count | share_count | save_count | reach | impression | avg_watch_time | completion_rate | total_watch_time | total_play_time | follower_gain
  metricValue Int    @map("metric_value")
  recordedAt DateTime @default(now()) @map("recorded_at")

  video Video @relation(fields: [videoId], references: [id], onDelete: Cascade)

  @@index([videoId, metricName, recordedAt])
  @@map("video_stats")
}

model VideoAudience {
  id         Int      @id @default(autoincrement())
  videoId    Int      @map("video_id")
  gender     String?  // male | female | other
  ageGroup   String?  @map("age_group") // 13-17 | 18-24 | 25-34 | 35-44 | 45+
  country    String?
  city       String?
  percentage Float    @default(0)

  video Video @relation(fields: [videoId], references: [id], onDelete: Cascade)

  @@map("video_audiences")
}

model VideoTrafficSource {
  id         Int      @id @default(autoincrement())
  videoId    Int      @map("video_id")
  source     String   // fyp | search | profile | following | hashtag | sound | other
  views      Int
  percentage Float    @default(0)

  video Video @relation(fields: [videoId], references: [id], onDelete: Cascade)

  @@map("video_traffic_sources")
}

model VideoRetention {
  id                  Int     @id @default(autoincrement())
  videoId             Int     @map("video_id")
  timePointSeconds    Int     @map("time_point_seconds")
  viewersAtPoint      Int     @map("viewers_at_point")
  percentageRemaining Float   @default(0) @map("percentage_remaining")

  video Video @relation(fields: [videoId], references: [id], onDelete: Cascade)

  @@index([videoId, timePointSeconds])
  @@map("video_retention")
}

model VideoKeyword {
  id          Int      @id @default(autoincrement())
  videoId     Int      @map("video_id")
  keyword     String
  searchCount Int      @map("search_count")
  percentage  Float    @default(0)

  video Video @relation(fields: [videoId], references: [id], onDelete: Cascade)

  @@map("video_keywords")
}

// ==========================================
// THREADS: Posts & Stats
// ==========================================

model ThreadPost {
  id              Int      @id @default(autoincrement())
  channelId       Int      @map("channel_id")
  platformPostId  String   @unique @map("platform_post_id")
  content         String?  @db.Text
  mediaUrls       String[] @map("media_urls")
  publishedAt     DateTime? @map("published_at")
  lastUpdatedAt   DateTime @default(now()) @updatedAt @map("last_updated_at")

  // Relations
  channel     Channel      @relation(fields: [channelId], references: [id], onDelete: Cascade)
  stats       ThreadStats[]
  comments    Comment[]

  @@map("thread_posts")
}

model ThreadStats {
  id         Int      @id @default(autoincrement())
  threadPostId Int    @map("thread_post_id")
  metricName String   @map("metric_name") // view_count | like_count | reply_count | quote_count | repost_count | share_count | profile_click | follower_gain
  metricValue Int     @map("metric_value")
  recordedAt DateTime @default(now()) @map("recorded_at")

  threadPost ThreadPost @relation(fields: [threadPostId], references: [id], onDelete: Cascade)

  @@index([threadPostId, metricName, recordedAt])
  @@map("thread_stats")
}

// ==========================================
// COMMENTS (TikTok + Threads unified)
// ==========================================

model Comment {
  id              Int      @id @default(autoincrement())
  channelId       Int      @map("channel_id")
  videoId         Int?     @map("video_id")
  threadPostId    Int?     @map("thread_post_id")
  platformCommentId String @unique @map("platform_comment_id")
  content         String   @db.Text
  authorUsername  String   @map("author_username")
  authorAvatar    String?  @map("author_avatar")
  platform        String   // tiktok | threads
  isReplied       Boolean  @default(false) @map("is_replied")
  commentedAt     DateTime @map("commented_at")

  // Relations
  channel    Channel      @relation(fields: [channelId], references: [id], onDelete: Cascade)
  video      Video?       @relation(fields: [videoId], references: [id], onDelete: Cascade)
  threadPost ThreadPost?  @relation(fields: [threadPostId], references: [id], onDelete: Cascade)
  replies    CommentReply[]

  @@index([channelId, platform, commentedAt])
  @@map("comments")
}

model CommentReply {
  id             Int      @id @default(autoincrement())
  commentId      Int      @map("comment_id")
  content        String   @db.Text
  isAiGenerated  Boolean  @default(false) @map("is_ai_generated")
  createdAt      DateTime @default(now()) @map("created_at")

  comment Comment @relation(fields: [commentId], references: [id], onDelete: Cascade)

  @@map("comment_replies")
}

// ==========================================
// MESSAGES (Unified Inbox)
// ==========================================

model Message {
  id                Int      @id @default(autoincrement())
  channelId         Int      @map("channel_id")
  platformMessageId String   @unique @map("platform_message_id")
  senderUsername    String   @map("sender_username")
  senderAvatar      String?  @map("sender_avatar")
  content           String   @db.Text
  platform          String   // tiktok | threads
  status            String   @default("unread") // unread | read | replied
  receivedAt        DateTime @map("received_at")

  // Relations
  channel     Channel       @relation(fields: [channelId], references: [id], onDelete: Cascade)
  replies     MessageReply[]
  aiClass     AiClassification?

  @@index([channelId, platform, receivedAt])
  @@map("messages")
}

model MessageReply {
  id             Int      @id @default(autoincrement())
  messageId      Int      @map("message_id")
  content        String   @db.Text
  mediaUrl       String?  @map("media_url")
  isAiGenerated  Boolean  @default(false) @map("is_ai_generated")
  createdAt      DateTime @default(now()) @map("created_at")

  message Message @relation(fields: [messageId], references: [id], onDelete: Cascade)

  @@map("message_replies")
}

// ==========================================
// FOLLOWERS
// ==========================================

model Follower {
  id                  Int      @id @default(autoincrement())
  channelId           Int      @map("channel_id")
  platformFollowerId  String   @map("platform_follower_id")
  username            String
  avatarUrl           String?  @map("avatar_url")
  followedAt          DateTime @map("followed_at")
  unfollowedAt        DateTime? @map("unfollowed_at")
  isActive            Boolean  @default(true) @map("is_active")

  channel          Channel           @relation(fields: [channelId], references: [id], onDelete: Cascade)
  snapshots        FollowerSnapshot[]

  @@unique([channelId, platformFollowerId])
  @@index([channelId, isActive, followedAt])
  @@map("followers")
}

model FollowerSnapshot {
  id           Int      @id @default(autoincrement())
  channelId    Int      @map("channel_id")
  snapshotDate DateTime @db.Date @map("snapshot_date")
  totalCount   Int      @map("total_count")
  newCount     Int      @map("new_count")
  lostCount    Int      @map("lost_count")

  channel Channel @relation(fields: [channelId], references: [id], onDelete: Cascade)

  @@unique([channelId, snapshotDate])
  @@map("follower_snapshots")
}

// ==========================================
// ANALYTICS (Daily aggregated cache)
// ==========================================

model AnalyticsDaily {
  id         Int      @id @default(autoincrement())
  channelId  Int      @map("channel_id")
  date       DateTime @db.Date
  platform   String   // tiktok | threads
  metrics    Json     // { views, likes, comments, shares, saves, followers }
  createdAt  DateTime @default(now()) @map("created_at")

  channel Channel @relation(fields: [channelId], references: [id], onDelete: Cascade)

  @@unique([channelId, date, platform])
  @@map("analytics_daily")
}

// ==========================================
// STAFF MANAGEMENT
// ==========================================

model Staff {
  id             Int      @id @default(autoincrement())
  ownerId        Int      @map("owner_id")
  email          String   @unique
  passwordHash   String   @map("password_hash")
  name           String
  role           String   @default("viewer") // admin | manager | editor | viewer
  permissions    String[] // ["comment.reply", "message.reply", "video.view", ...]
  isActive       Boolean  @default(true) @map("is_active")
  lastLoginAt    DateTime? @map("last_login_at")
  createdAt      DateTime @default(now()) @map("created_at")

  // Relations
  owner    User             @relation("StaffOwner", fields: [ownerId], references: [id], onDelete: Cascade)
  activity StaffActivityLog[]

  @@map("staff")
}

model StaffActivityLog {
  id           Int      @id @default(autoincrement())
  staffId      Int      @map("staff_id")
  action       String   // login | logout | create | update | delete | export | reply_comment | reply_message
  targetType   String?  @map("target_type") // video | thread | comment | message | report | channel
  targetId     Int?     @map("target_id")
  details      Json?
  ipAddress    String?  @map("ip_address")
  createdAt    DateTime @default(now()) @map("created_at")

  staff Staff @relation(fields: [staffId], references: [id], onDelete: Cascade)

  @@index([staffId, createdAt])
  @@map("staff_activity_logs")
}

// ==========================================
// AI CLASSIFICATION
// ==========================================

model AiClassification {
  id              Int      @id @default(autoincrement())
  contentId       Int      @map("content_id")  // FK comment_id hoặc message_id
  contentType     String   @map("content_type") // comment | message
  classification  String   // spam | customer | lead | question | neutral
  leadScore       Float?   @map("lead_score")   // 0-100 điểm
  summary         String?  @db.Text
  classifiedAt    DateTime @default(now()) @map("classified_at")

  @@unique([contentId, contentType])
  @@index([contentType, classification])
  @@map("ai_classifications")
}

// ==========================================
// REPORTS
// ==========================================

model ReportJob {
  id              Int      @id @default(autoincrement())
  userId          Int      @map("user_id")
  channelId       Int?     @map("channel_id")
  reportType      String   @map("report_type") // channel | video | threads
  format          String   // xlsx | csv | pdf
  dateRangeStart  String   @map("date_range_start") // stored as ISO string
  dateRangeEnd    String   @map("date_range_end")
  status          String   @default("pending") // pending | processing | completed | failed
  createdAt       DateTime @default(now()) @map("created_at")
  completedAt     DateTime? @map("completed_at")

  // Relations
  user      User       @relation(fields: [userId], references: [id], onDelete: Cascade)
  files     ReportFile[]

  @@index([userId, status, createdAt])
  @@map("report_jobs")
}

model ReportFile {
  id          Int      @id @default(autoincrement())
  jobId       Int      @map("job_id")
  fileUrl     String   @map("file_url")
  fileType    String   @map("file_type") // xlsx | csv | pdf
  fileSize    Int      @map("file_size") // bytes
  generatedAt DateTime @default(now()) @map("generated_at")

  job ReportJob @relation(fields: [jobId], references: [id], onDelete: Cascade)

  @@map("report_files")
}
```

---

## Relationships Summary

```
User (1) ──┬─→ Account (*) ──→ Channel (*)
            │
            ├─→ Staff (*) ──→ StaffActivityLog (*)
            │
            └─→ ReportJob (*) ──→ ReportFile (*)

Channel (1) ──┬─→ Video (*) ──┬─→ VideoStats (*)
               │              ├─→ VideoAudience (*)
               │              ├─→ VideoTrafficSource (*)
               │              ├─→ VideoRetention (*)
               │              └─→ VideoKeyword (*)
               │
               ├─→ ThreadPost (*) ──→ ThreadStats (*)
               │
               ├─→ Comment (*) ──→ CommentReply (*)
               │
               ├─→ Message (*) ──→ MessageReply (*)
               │
               ├─→ Follower (*) ──→ FollowerSnapshot (*)
               │
               └─→ AnalyticsDaily (*)

Comment/Msg ──→ AiClassification (0..1)
```

---

## Index Strategy

```sql
-- Dashboard queries nhanh: lấy stats theo channel + date range
CREATE INDEX idx_analytics_daily_channel_date ON analytics_daily(channel_id, date, platform);

-- Video list: lấy video của channel, sort by published_at
CREATE INDEX idx_videos_channel_pub ON videos(channel_id, published_at DESC);

-- Comments: inbox theo channel + platform
CREATE INDEX idx_comments_channel_platform_date ON comments(channel_id, platform, commented_at DESC);

-- Messages: inbox theo channel + status
CREATE INDEX idx_messages_channel_status_date ON messages(channel_id, status, received_at DESC);

-- Follower tracking
CREATE INDEX idx_followers_channel_active ON followers(channel_id, is_active, followed_at DESC);
CREATE INDEX idx_follower_snapshots_channel_date ON follower_snapshots(channel_id, snapshot_date DESC);

-- Staff activity log
CREATE INDEX idx_staff_activity_staff_date ON staff_activity_logs(staff_id, created_at DESC);

-- Video stats: query metrics theo video + metric type
CREATE INDEX idx_video_stats_video_metric ON video_stats(video_id, metric_name, recorded_at DESC);

-- Worker queries: sync data mới nhất
CREATE INDEX idx_videos_last_updated ON videos(last_updated_at);
CREATE INDEX idx_thread_posts_last_updated ON thread_posts(last_updated_at);
```
