# Kế hoạch triển khai chức năng thực tế cho Agent

> Mục tiêu: biến skeleton hiện tại thành sản phẩm có dữ liệu thật theo từng vertical slice có thể chạy, test và nghiệm thu độc lập.
>
> Phạm vi v1: TikTok + Threads, single-tenant, nhiều account/channel, dashboard, nội dung, comment, inbox, follower, báo cáo, AI và staff RBAC.

## 1. Trạng thái xuất phát

- Backend FastAPI, PostgreSQL/Prisma, Redis và schema 23 model đã có khung.
- TikTok OAuth login/callback và refresh JWT đã có một phần.
- TikTok Display/Business client đã có code nền.
- Chỉ route `auth` có logic tương đối hoàn chỉnh; `staff` đang trả dữ liệu giả; 9 route module còn lại chưa có endpoint.
- Các Celery task và phần lớn service mới là placeholder.
- Frontend đang đọc `mockData.ts`, chưa có API client/query layer thực tế.
- Chưa có migration, seed, contract test, integration test và quy trình sync chạy hoàn chỉnh.

## 2. Quyết định phải chốt trước khi code tính năng

Agent thực hiện Batch 0 phải ghi lại quyết định trong `docs/adr/`:

1. **Nguồn dữ liệu theo capability**
   - Lập ma trận cho từng platform: OAuth, profile, video/post, insight, comment read/reply/delete, inbox read/reply, follower list.
   - Chức năng provider không hỗ trợ phải trả `capability=false` hoặc lỗi `501 provider_feature_unsupported`; không giả lập thành công.
   - Có adapter interface chung, nhưng payload raw của từng provider phải được lưu để debug.

2. **Authentication**
   - Access token sống ngắn, frontend giữ trong memory.
   - Refresh token luân phiên trong cookie `HttpOnly + Secure + SameSite=Lax`.
   - OAuth callback set session rồi redirect về frontend; không để provider token xuất hiện trên URL/frontend.
   - Provider access/refresh token phải mã hóa khi lưu DB.

3. **Backend là chủ sở hữu dữ liệu**
   - Bỏ Prisma schema ở frontend; frontend chỉ dùng REST/OpenAPI types.
   - Mọi filter dữ liệu bắt buộc theo `user_id/account_id/channel_id` lấy từ session và quyền, không tin ID do client gửi.

4. **Sync bất đồng bộ**
   - API chỉ enqueue job, worker gọi provider, normalize rồi upsert trong transaction.
   - Mỗi job có idempotency key, cursor, retry/backoff, trạng thái và error code.
   - Redis dùng cho queue/cache/lock; PostgreSQL là nguồn sự thật.

## 3. Migration dữ liệu bắt buộc

Phải hoàn thành trước khi mở rộng route:

- Thêm `passwordHash` hoặc bảng `StaffCredential`; thêm `RefreshSession` để revoke/rotate refresh token.
- Thêm trạng thái channel: `status`, `lastSyncedAt`, `syncError`, `deletedAt`.
- Thêm `SyncJob`/`SyncRun`: provider, resource, cursor, status, attempts, started/completed, error.
- Đổi `VideoStats` và `ThreadStats` thành time-series snapshot; không dùng `unique(videoId/postId)` nếu cần biểu đồ lịch sử.
- Mở rộng analytics: likes, comments, shares, saves, reach/impressions, watch time nếu provider cung cấp.
- Đổi follower snapshot thành snapshot theo channel/account/date; model hiện tại gắn từng follower không phù hợp biểu đồ tổng.
- Thêm `Conversation`; chuẩn hóa `Message.conversationId`, participant, lastMessageAt, unreadCount.
- Thêm quan hệ thật giữa `ReportJob` và `ReportFile`.
- Thêm `WebhookEvent` nếu provider có webhook: providerEventId unique, receivedAt, processedAt, payload, error.
- Chuẩn hóa enum: platform, role, job status, reply status, direction, report format.
- Tạo migration đầu tiên, seed user/channel demo và script reset DB cho development/test.

## 4. Chuẩn API chung

Mọi API `/api/v1` phải tuân theo:

- Response thành công: object trực tiếp; collection dùng `{items, page, page_size, total, next_cursor}`.
- Error: `{error: {code, message, details, request_id}}`.
- Thời gian ISO-8601 UTC; tiền tố ngày dùng `start_at`, `end_at`, timezone mặc định từ user.
- Pagination mặc định cursor cho feed/message; page/page_size cho màn quản trị nhỏ.
- Sort theo whitelist, không truyền tên cột DB tùy ý.
- Endpoint mutation hỗ trợ `Idempotency-Key` khi có thể gửi lại hoặc tạo job.
- `401` chưa đăng nhập, `403` thiếu quyền, `404` không thuộc tenant, `409` xung đột/idempotency, `422` input sai, `429` rate limit, `502` provider lỗi, `503` phụ thuộc tạm ngưng.
- Mọi route có Pydantic request/response schema, auth dependency, RBAC, OpenAPI example và test.

## 5. Danh sách API cần có

### P0 — bắt buộc để MVP chạy thật

#### System

| Method | Path | Mục đích |
|---|---|---|
| GET | `/health/live` | Process còn sống, không kiểm tra dependency |
| GET | `/health/ready` | Kiểm tra DB, Redis và worker/queue |

#### Auth, account và channel

| Method | Path | Mục đích |
|---|---|---|
| GET | `/auth/tiktok/authorize` | Tạo state/PKCE và trả URL OAuth |
| GET | `/auth/tiktok/callback` | Exchange code, liên kết account, tạo session |
| GET | `/auth/threads/authorize` | Bắt đầu OAuth Threads/Instagram |
| GET | `/auth/threads/callback` | Exchange code và liên kết account |
| POST | `/auth/login` | Staff đăng nhập email/password |
| POST | `/auth/refresh` | Rotate session và cấp access token mới |
| POST | `/auth/logout` | Revoke session hiện tại, xóa cookie |
| POST | `/auth/logout-all` | Revoke toàn bộ session của user |
| GET | `/auth/me` | User, role, permissions và active channel |
| GET | `/accounts` | Danh sách account đã liên kết, token health/capabilities |
| DELETE | `/accounts/{account_id}` | Disconnect mềm, dừng sync và revoke nếu provider hỗ trợ |
| GET | `/channels` | Danh sách channel được phép truy cập |
| GET | `/channels/{channel_id}` | Chi tiết channel, capability và trạng thái sync |
| PATCH | `/channels/{channel_id}` | Sửa tên nội bộ/trạng thái/timezone |
| POST | `/channels/{channel_id}/activate` | Chọn channel đang thao tác |
| POST | `/channels/{channel_id}/sync` | Enqueue sync thủ công theo resource |
| GET | `/channels/{channel_id}/sync-status` | Lần sync cuối, job đang chạy và lỗi gần nhất |

#### Dashboard và video TikTok

| Method | Path | Mục đích |
|---|---|---|
| GET | `/analytics/overview` | KPI tổng theo channel và khoảng thời gian |
| GET | `/analytics/timeseries` | Chuỗi thời gian theo metric/granularity |
| GET | `/analytics/top-content` | Nội dung tốt/kém nhất theo metric |
| GET | `/videos` | Search/filter/sort/paginate video theo channel |
| GET | `/videos/{video_id}` | Metadata và snapshot KPI mới nhất |
| GET | `/videos/{video_id}/insights` | Audience, traffic, retention, keyword và lịch sử stats |

### P1 — sản phẩm quản trị nội dung đầy đủ

#### Threads

| Method | Path | Mục đích |
|---|---|---|
| GET | `/threads` | Danh sách bài Threads |
| GET | `/threads/{post_id}` | Chi tiết và insight bài đăng |

#### Comment

| Method | Path | Mục đích |
|---|---|---|
| GET | `/comments` | Unified list, filter platform/content/replied/flag/category |
| GET | `/comments/{comment_id}` | Chi tiết, thread reply và classification |
| POST | `/comments/{comment_id}/replies` | Gửi reply qua provider, ghi trạng thái local |
| POST | `/comments/bulk-replies` | Tạo batch job; trả job ID thay vì chờ toàn bộ |
| DELETE | `/comments/{comment_id}` | Xóa/hide trên provider nếu được hỗ trợ |

#### Inbox

| Method | Path | Mục đích |
|---|---|---|
| GET | `/conversations` | Danh sách hội thoại theo channel/platform/unread |
| GET | `/conversations/{conversation_id}` | Metadata participant và trạng thái |
| GET | `/conversations/{conversation_id}/messages` | Cursor pagination lịch sử tin nhắn |
| POST | `/conversations/{conversation_id}/messages` | Gửi text/attachment khi provider hỗ trợ |
| POST | `/conversations/{conversation_id}/read` | Mark read local và provider nếu có |

#### Follower

| Method | Path | Mục đích |
|---|---|---|
| GET | `/followers` | Danh sách follower nếu provider cho phép |
| GET | `/followers/summary` | Tổng, mới, mất trong kỳ |
| GET | `/followers/timeseries` | Biểu đồ tăng trưởng theo ngày/tuần/tháng |

### P2 — vận hành, AI và báo cáo

#### AI

| Method | Path | Mục đích |
|---|---|---|
| POST | `/ai/comment-suggestions` | 1–3 gợi ý; không tự gửi |
| POST | `/ai/conversation-suggestions` | Gợi ý dựa trên lịch sử hội thoại |
| POST | `/ai/classifications` | Spam/sentiment/intent/lead score có structured output |
| POST | `/ai/conversation-summaries` | Tóm tắt hội thoại dài |
| GET | `/ai/settings` | Model, tone, language, quota đã che secret |
| PATCH | `/ai/settings` | Admin cập nhật policy, không nhận API key dạng trả ngược |

#### Reports

| Method | Path | Mục đích |
|---|---|---|
| POST | `/reports` | Tạo report job với type/filter/format |
| GET | `/reports` | Lịch sử report của user |
| GET | `/reports/{job_id}` | Trạng thái/progress/error |
| GET | `/reports/{job_id}/download` | Signed URL ngắn hạn hoặc stream có auth |
| DELETE | `/reports/{job_id}` | Xóa file/job theo quyền |

#### Staff và audit

| Method | Path | Mục đích |
|---|---|---|
| GET | `/staff` | Danh sách staff |
| POST | `/staff/invitations` | Mời staff, role và channel được phép |
| PATCH | `/staff/{staff_id}` | Đổi role/trạng thái/phạm vi account |
| DELETE | `/staff/{staff_id}` | Disable staff và revoke session |
| GET | `/staff/activity` | Audit log có filter và pagination |

#### Job vận hành

| Method | Path | Mục đích |
|---|---|---|
| GET | `/jobs/{job_id}` | Trạng thái sync/bulk/report dùng chung |
| POST | `/jobs/{job_id}/retry` | Admin retry job failed có kiểm soát |
| POST | `/webhooks/{provider}` | Nhận event, verify signature và deduplicate |

## 6. Roadmap giao cho agent

Mỗi batch phải tạo PR/commit độc lập, migration đi cùng code sử dụng migration đó. Không bắt đầu batch kế tiếp nếu gate của batch hiện tại chưa đạt.

### Batch 0 — Làm nền có thể kiểm thử (2–3 ngày)

**Công việc**

- Chốt ADR, capability matrix và chuẩn error/pagination.
- Sửa schema theo mục 3, tạo migration/seed.
- Thêm settings validation; production không được dùng secret mặc định.
- Tạo app factory để test không cần khởi động toàn bộ dependency thật.
- Thiết lập pytest, database test, Redis test, frontend lint/typecheck/build.
- Thêm live/ready health và request ID/log JSON.

**Gate**

- Một lệnh dựng DB + migrate + seed thành công.
- Backend test và frontend build chạy trong CI.
- `/health/live`, `/health/ready`, `/docs` hoạt động.

### Batch 1 — Auth → Account → Channel (3–5 ngày)

**Công việc**

- Hoàn thiện TikTok OAuth, token encryption, refresh/revoke và account linking.
- Thêm Threads OAuth qua adapter riêng.
- Thêm staff credential/login, refresh session rotation, logout.
- CRUD account/channel, active channel và RBAC theo resource ownership.
- Frontend bỏ login mock, thêm auth bootstrap, route guard và channel switcher.

**Gate**

- OAuth callback tạo đúng một user/account/channel khi retry.
- Refresh token cũ không dùng lại được sau rotation.
- Viewer không gọi mutation; user không đọc được channel ngoài quyền.
- UI đăng nhập và đổi channel dùng API thật.

### Batch 2 — TikTok sync → Video → Dashboard (5–7 ngày)

**Công việc**

- Hoàn thiện provider adapter: profile, video list, video stats/insight theo capability.
- Worker sync dùng cursor, distributed lock, idempotent upsert, retry/backoff.
- Lưu raw payload có giới hạn retention và dữ liệu normalized.
- Thêm cache analytics; invalidation sau sync thành công.
- Implement API analytics/video P0 và nối dashboard/video frontend với React Query.

**Gate MVP kỹ thuật**

- Connect account → bấm sync → job hoàn thành → DB có dữ liệu → UI hiển thị mà không dùng mock.
- Chạy lại cùng cursor không nhân đôi record.
- Dashboard p95 dưới 2 giây trên seed data mục tiêu.
- Provider rate limit/token expired có error code và retry đúng.

### Batch 3 — Threads vertical slice (3–5 ngày)

**Công việc**

- Implement Threads profile/post/insight adapter và scheduled sync.
- API list/detail Threads, analytics hợp nhất theo platform.
- Hoàn thiện UI Threads và trạng thái unsupported/degraded.

**Gate**

- Một Threads channel sync và hiển thị post thật end-to-end.
- Field provider không có được trả `null + capabilities`, không bịa số 0.

### Batch 4 — Unified comments (4–6 ngày)

**Công việc**

- Sync comment TikTok/Threads, deduplicate và giữ parent-child.
- List/detail/reply/delete theo capability; reply dùng outbox/job để tránh gửi trùng.
- Bulk reply là async job, giới hạn batch và rate limit.
- UI bỏ mock, có optimistic state an toàn và retry lỗi.

**Gate**

- Reply chỉ ghi `sent` sau khi provider xác nhận.
- Retry không gửi hai lần khi request timeout.
- Bulk job có progress, partial failure và audit log.

### Batch 5 — Inbox và follower (4–6 ngày)

**Công việc**

- Tạo Conversation model và API REST theo mục P1.
- Poll/webhook message, cursor pagination, unread count và mark-read.
- Snapshot follower theo channel; summary/timeseries và list nếu provider hỗ trợ.
- Nối UI Messages/Followers với API thật.

**Gate**

- Hội thoại sắp xếp đúng theo `lastMessageAt`, không N+1 query.
- Tin nhắn gửi lại an toàn bằng idempotency key.
- Biểu đồ follower lấy snapshot lịch sử, không suy diễn từ danh sách hiện tại.

### Batch 6 — Staff RBAC và audit (2–4 ngày)

**Công việc**

- Invitation/login/disable staff, scope theo account/channel.
- Permission map tập trung; audit mọi mutation nhạy cảm.
- UI staff và activity log.

**Gate**

- Có test ma trận role × endpoint.
- Disable staff làm session đang mở mất hiệu lực.

### Batch 7 — AI và reports (4–6 ngày)

**Công việc**

- OpenAI structured output, timeout/retry, quota, cost log và PII minimization.
- AI chỉ suggest mặc định; gửi reply vẫn qua endpoint comment/message và quyền user.
- Report async CSV/XLSX/PDF, upload object storage, signed URL có thời hạn.
- UI progress/report history và AI suggestion review.

**Gate**

- AI output được validate; lỗi model không làm mất nội dung người dùng nhập.
- Report lớn chạy worker, không block API; download không lộ file của user khác.

### Batch 8 — Hardening và production (3–5 ngày)

**Công việc**

- Rate limit theo user/IP/provider, CORS allowlist, security headers, secret scan.
- Contract/integration/E2E test cho ba luồng chính.
- Sentry/metrics: request latency, queue depth, sync duration/error, provider 429, AI cost.
- Backup/restore drill, retention cleanup, CI/CD và rollback migration.

**Gate production**

- E2E: login → connect → sync → dashboard/video.
- E2E: comment/message → suggest → duyệt → gửi (nếu capability hỗ trợ).
- E2E: tạo report → worker → tải file.
- Không còn import `mockData.ts` trong production pages.

## 7. Quy tắc làm việc cho agent

Mỗi lần agent nhận một batch:

1. Đọc batch, schema liên quan, route/service hiện tại và capability matrix.
2. Viết checklist file sẽ sửa, migration và test trước khi code.
3. Làm một vertical slice nhỏ nhất chạy end-to-end; không tạo thêm placeholder.
4. Không sửa API contract tùy ý. Nếu cần đổi, cập nhật tài liệu và nêu breaking change.
5. Mỗi endpoint phải có happy path, auth/RBAC, ownership, validation, provider failure và test.
6. Không gọi provider thật trong unit test; dùng fake adapter/recorded fixture đã loại secret.
7. Chạy format/lint/typecheck/test/build và báo rõ lệnh cùng kết quả.
8. Kết thúc batch bằng: file đã đổi, migration, API mới, test, rủi ro còn lại và cách rollback.

## 8. Thứ tự ưu tiên nếu nguồn lực hạn chế

1. Batch 0–2: TikTok MVP chạy thật.
2. Batch 3: Threads read-only analytics.
3. Batch 4: Comment read/reply nếu provider cấp quyền.
4. Batch 6: Staff nếu có nhiều người vận hành.
5. Batch 7: CSV/XLSX trước PDF; AI suggest trước auto-classification.
6. Inbox/follower list chỉ triển khai sau khi capability spike xác nhận API có dữ liệu cần thiết.

Không đưa vào v1: post scheduling, content creation, competitor analytics, mobile app, multi-tenant organization và auto-send AI reply.

## 9. Definition of Done toàn dự án

- Không còn route trả dữ liệu giả hoặc service chỉ có docstring trong module đã công bố hoàn thành.
- OpenAPI là nguồn contract; frontend types sinh hoặc kiểm tra từ contract.
- Migration chạy được từ DB trống và nâng cấp được từ phiên bản trước.
- API không rò provider token, secret, dữ liệu cross-user hoặc stack trace.
- Mọi job có trạng thái quan sát được, retry hữu hạn và idempotency.
- Các trang MVP không dùng mock data, có loading/empty/error/permission states.
- CI bắt buộc pass backend tests, frontend lint/typecheck/build và E2E smoke.
- README/Quick Start, `.env.example`, seed và runbook production được cập nhật đúng code.
