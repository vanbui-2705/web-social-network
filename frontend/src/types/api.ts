export type User = { id: string; email: string | null; full_name: string | null; role: string; active_channel_id: string | null };
export type Channel = { id: string; account_id: string; name: string; platform: string; handle: string; follower_count: number | null; verified: boolean; status: string; timezone: string; last_synced_at: string | null; sync_error: string | null };
export type Stats = { views: number; likes: number; comments: number; shares: number; bookmarks: number; engagement_rate: number; fetched_at: string };
export type Video = { id: string; channel_id: string; platform_id: string; description: string | null; cover_url: string | null; video_url: string | null; hashtags: string[]; published_at: string | null; stats: Stats | null };
export type Overview = { views: number; likes: number; comments: number; shares: number; saves: number; followers: number | null; videos: number; engagement_rate: number };
export type TimePoint = { date: string; views: number; likes: number; comments: number; shares: number };
