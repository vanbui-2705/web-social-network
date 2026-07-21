-- Development-only seed. Tokens below are inert placeholders.
INSERT INTO "users" (
    "id", "email", "fullName", "isActive", "createdAt", "updatedAt"
) VALUES (
    '00000000-0000-0000-0000-000000000001',
    'demo@example.com',
    'Demo Owner',
    true,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
) ON CONFLICT ("id") DO NOTHING;

UPDATE "users"
SET "email" = 'demo@example.com',
    "passwordHash" = '$2b$12$aRwkFIJOtJZ9xzjI3gj5R.JTzEXfwKozEvFAoiPRMS2Rh0QFcIakG'
WHERE "id" = '00000000-0000-0000-0000-000000000001';

INSERT INTO "accounts" (
    "id", "userId", "platform", "platformUid", "username", "displayName",
    "accessToken", "scopes", "integrationType", "isActive", "createdAt", "updatedAt"
) VALUES (
    '00000000-0000-0000-0000-000000000002',
    '00000000-0000-0000-0000-000000000001',
    'tiktok',
    'development-demo-account',
    'demo_channel',
    'Demo TikTok Channel',
    'development-only-not-a-real-token',
    '',
    'display',
    true,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
) ON CONFLICT ("id") DO NOTHING;

INSERT INTO "channels" (
    "id", "userId", "accountId", "name", "platform", "handle",
    "followerCount", "verified", "status", "timezone", "createdAt", "updatedAt"
) VALUES (
    '00000000-0000-0000-0000-000000000003',
    '00000000-0000-0000-0000-000000000001',
    '00000000-0000-0000-0000-000000000002',
    'Demo TikTok Channel',
    'tiktok',
    '@demo_channel',
    0,
    false,
    'active',
    'Asia/Ho_Chi_Minh',
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
) ON CONFLICT ("id") DO NOTHING;

INSERT INTO "staff" (
    "id", "userId", "role", "assignedAccounts", "createdAt", "updatedAt"
) VALUES (
    '00000000-0000-0000-0000-000000000004',
    '00000000-0000-0000-0000-000000000001',
    'admin',
    '[]',
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
) ON CONFLICT ("id") DO NOTHING;
