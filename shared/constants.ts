// Shared constants between FE & BE

export const ROLES = ["admin", "manager", "editor", "viewer"] as const;
export const PLATFORMS = ["tiktok", "threads"] as const;

export const PERMISSIONS = {
  videos: ["videos.read", "videos.write"],
  threads: ["threads.read", "threads.write"],
  comments: ["comments.read", "comments.write"],
  messages: ["messages.read", "messages.write"],
  followers: ["followers.read"],
  analytics: ["analytics.read"],
  reports: ["reports.read", "reports.write"],
} as const;

export const TIME_RANGES = ["7d", "30d", "90d", "1y"] as const;
export const REPORT_FORMATS = ["xlsx", "csv", "pdf"] as const;
