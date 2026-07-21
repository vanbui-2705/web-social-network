# ADR-0001: FastAPI owns application data and provider access

- Status: Accepted
- Date: 2026-07-20

## Context

The repository contains a FastAPI backend and a separate Prisma schema under the frontend. Allowing both applications to access PostgreSQL would duplicate authorization and business rules.

## Decision

- FastAPI is the only application that reads or mutates application tables.
- The frontend consumes versioned REST endpoints and does not instantiate Prisma.
- PostgreSQL is the source of truth. Redis is limited to cache, locks, OAuth state and queues.
- Provider calls go through provider adapters and asynchronous sync jobs.
- Provider tokens never leave the backend and must be encrypted at rest before production rollout.

## Consequences

- `frontend/prisma` is deprecated and will be removed after frontend types are derived from OpenAPI.
- Authorization and tenant/channel ownership are enforced once in backend dependencies.
- Sync operations need idempotency, cursor persistence and observable job status.
