# Cách Senior Engineers Lên Kế Hoạch Dự Án

> Phương pháp planning được dùng bởi senior devs tại FAANG + top startups.
> Áp dụng cho dự án Social Media Manager.

---

## 1. DOCUMENT CHAIN

```
PRD       →     TDD/RFC      →      ADRs       →  Implementation Plan  →  Exec
(Mục đích)      (Cách làm)        (Quyết định)      (Task breakdown)        (Code)
```

### 1.1 PRD - Product Requirements Document
**Câu hỏi: "Làm CÁI GÌ và TẠI SAO?"**

Structure:
- Overview: Background + Objectives + Target Users + Success Metrics
- User Personas + Use Case Map (UC table với priority)
- Feature Requirements: P0 (MVP) / P1 (Launch) / P2 (Post-launch)
- Non-Functional Requirements: Performance, Security, Scalability
- Out of Scope: Explicit list → ngăn scope creep
- Risks + Mitigation

Quality check:
- Mỗi feature có acceptance criteria đo lường được
- "Support 1000 concurrent users" — NOT "handle lots of users"
- Edge cases + error states đã định nghĩa

### 1.2 TDD / RFC - Technical Design Document
**Câu hỏi: "Làm NHƯ THẾ NÀO?"**

Structure:
- Summary (2-3 câu): Vấn đề + Giải pháp
- Context & Motivation: Tại sao cần? References?
- Proposed Solution: Architecture diagram + API design + Data model + Algorithm
- Alternatives: Option A/B + Pros/Cons + Why rejected?
- Trade-offs: Đánh đổi gì? Vì sao chấp nhận?
- Security: AuthZ, validation, rate limiting
- Testing: Unit / Integration / E2E
- Rollout: Feature flags, canary, rollback
- Open Questions: Còn gì cần research?
- Timeline Estimate: Task breakdown

Quality check:
- Có diagram (Mermaid/Excalidraw)
- Không có "magic" — mọi quyết định có giải thích
- Alternatives section chứng tỏ đã cân nhắc kỹ

### 1.3 ADRs - Architecture Decision Records
**Ghi lại: "TẠI SAO CHỌN X thay vì Y"**

Structure (MADR format):
- Status: Proposed / Accepted / Deprecated / Superseded
- Context: Vấn đề + constraints
- Decision: Quyết định
- Consequences: Positive + Negative + Neutral
- Alternatives: Option + lý do reject

Ví dụ cho dự án:
- ADR-001: FastAPI vs NestJS → FastAPI (native AI libs, crawling tốt)
- ADR-002: Prisma vs SQLAlchemy → Prisma (migration auto, type-safe)
- ADR-003: Redis caching strategy → TTL 30min, BE worker refresh

### 1.4 Implementation Plan
**"LÀM THEO BƯỚC NÀO"**

Structure:
- Phase breakdown: Goal + Tasks + Deliverable + Timeline
- Task format: [ID] Description (h) / Approach / Files / Dependencies / DoD
- Dependency graph: Mermaid flowchart
- Risk register: Probability + Impact + Mitigation

Task quality:
- Mỗi task ≤ 4h (max 8h)
- Definition of Done rõ ràng
- Dependencies explicit
- Parallel tasks identified

---

## 2. TIÊU CHUẨN CHẤT LƯỢNG

| Document | Pass Criteria |
|----------|---------------|
| PRD | Feature có AC đo lường được, scope rõ |
| TDD | Có diagram, alternatives, trade-offs |
| ADR | Context + Consequence + Alternatives |
| Plan | Task ≤ 4h, DoD rõ, dependency graph |

---

## 3. WORKFLOW CHUẨN

```
1. PRD draft → PM + Senior Dev review      [Setup]
2. TDD draft → Tech Lead review             [Setup]
3. ADRs written cho mỗi quyết định lớn      [Setup]
4. Implementation plan broken into tasks    [Setup]
5. Code → test → PR → review → merge        [Each task]
6. Deploy → monitor → iterate               [Per phase]
```

---

Generated: 2026-07-13
