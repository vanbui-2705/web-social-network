// Shared TypeScript types — mirrored between FE & any BE dumps

export interface Video {
  id: string;
  channelId: string;
  platform: "tiktok" | "threads";
  description?: string;
  coverUrl?: string;
  hashtags: string[];
  publishedAt?: string;
  stats?: VideoStats;
}

export interface VideoStats {
  views: number;
  likes: number;
  comments_count: number;
  shares: number;
  bookmarks: number;
  engagementRate: number;
}

export interface VideoAudience {
  region: string;
  gender: string;
  ageGroup: string;
  percentage: number;
}

export interface VideoRetentionPoint {
  second: number;
  percentage: number;
}

export interface ThreadPost {
  id: string;
  platformId: string;
  text?: string;
  mediaUrls: string[];
  likeCount: number;
  replyCount: number;
  repostCount: number;
  createdAt: string;
}

export interface Comment {
  id: string;
  text: string;
  authorUsername: string;
  authorAvatar?: string;
  isFlagged: boolean;
  createdAt: string;
  aiClassification?: AiClassification;
}

export interface AiClassification {
  id: string;
  category: "spam" | "question" | "complaint" | "praise" | "lead";
  summary?: string;
}

export interface Message {
  id: string;
  ConversationId: string;
  direction: "inbound" | "outbound";
  text?: string;
  readAt?: string;
  aiClassification?: AiClassification;
}

export interface Follower {
  id: string;
  username: string;
  displayName?: string;
  avatarUrl?: string;
  isFollower: boolean;
  followedAt?: string;
}

export interface Channel {
  id: string;
  name: string;
  platform: "tiktok" | "threads";
  handle: string;
  followerCount?: number;
  verified: boolean;
}

export interface ReportJob {
  id: string;
  type: "video" | "thread" | "follower" | "custom";
  format: "xlsx" | "csv" | "pdf";
  status: "queued" | "running" | "done" | "failed";
  createdAt: string;
}
