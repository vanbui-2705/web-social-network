# Provider capability matrix

This matrix is a release gate, not a promise. Each `VERIFY` item must be confirmed with the approved application, scopes and real sandbox/account before its UI action is enabled.

| Capability | TikTok Display | TikTok Business | Threads/Instagram | v1 behavior |
|---|---|---|---|---|
| OAuth/account profile | IMPLEMENTED | NOT USED | IMPLEMENTED | Requires provider credentials and approved redirect |
| Content list | IMPLEMENTED | NOT USED | IMPLEMENTED | Scheduled and manual normalized sync |
| Content insights | PARTIAL | NOT USED | IMPLEMENTED | Missing metrics return `null`, never fabricated |
| Comment list | UNSUPPORTED | NOT USED | IMPLEMENTED | Threads replies are normalized as comments |
| Comment reply/delete | UNSUPPORTED | NOT USED | IMPLEMENTED | Unsupported calls return HTTP 501 |
| Direct messages | UNSUPPORTED | NOT USED | UNSUPPORTED | Read model exists; sending returns HTTP 501 |
| Follower totals | IMPLEMENTED | NOT USED | VERIFY | Stored as channel snapshots |
| Follower identity list | VERIFY | VERIFY | VERIFY | Optional; summary can work without identity list |
| Webhooks | VERIFY | VERIFY | VERIFY | Polling fallback with documented interval |

## Adapter contract

Every provider adapter reports capabilities for the connected account and implements normalized errors for authentication, permission, rate limit, unavailable feature, bad payload and temporary provider failure.

Raw responses used for debugging must have secrets removed and an explicit retention expiry.
