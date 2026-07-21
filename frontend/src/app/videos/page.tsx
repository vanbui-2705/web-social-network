"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { Play, Search } from "lucide-react";
import { api, apiMessage } from "@/lib/api";
import { useAuthStore } from "@/store/auth-store";
import type { Video } from "@/types/api";

const number = new Intl.NumberFormat("vi-VN", { notation: "compact", maximumFractionDigits: 1 });

export default function VideosPage() {
  const router = useRouter(); const channelId = useAuthStore((s) => s.activeChannelId); const [search, setSearch] = useState("");
  const videos = useQuery({ queryKey: ["channel-data", channelId, "videos", search], enabled: Boolean(channelId), queryFn: async () => (await api.get<{items: Video[]; total: number}>("/videos", { params: { channel_id: channelId, search: search || undefined } })).data });
  return <div><div className="page-heading"><div><span className="eyebrow">Thư viện nội dung</span><h1>Video</h1></div><div className="search-field"><Search size={17}/><input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Tìm trong mô tả…"/></div></div>
    {!channelId ? <div className="page-state glass-panel"><h2>Chọn một kênh để xem video</h2></div> : videos.isLoading ? <div className="page-state glass-panel"><div className="spinner"/><p>Đang tải video…</p></div> : videos.error ? <div className="page-state glass-panel"><h2>Không tải được video</h2><p>{apiMessage(videos.error)}</p></div> :
    <div className="glass-panel table-panel">{videos.data?.items.length ? <table className="data-table"><thead><tr><th>Nội dung</th><th>Ngày đăng</th><th>Lượt xem</th><th>Thích</th><th>Bình luận</th><th>Chia sẻ</th></tr></thead><tbody>{videos.data.items.map((video) => <tr key={video.id} onClick={() => router.push(`/videos/${video.id}`)}><td><div className="video-cell"><div className="video-thumb">{video.cover_url ? <img src={video.cover_url} alt=""/> : <Play size={16}/>}</div><div><strong>{video.description || "Không có mô tả"}</strong><span>{video.platform_id}</span></div></div></td><td>{video.published_at ? new Date(video.published_at).toLocaleDateString("vi-VN") : "—"}</td><td>{number.format(video.stats?.views ?? 0)}</td><td>{number.format(video.stats?.likes ?? 0)}</td><td>{number.format(video.stats?.comments ?? 0)}</td><td>{number.format(video.stats?.shares ?? 0)}</td></tr>)}</tbody></table> : <div className="empty-state">{search ? "Không tìm thấy video phù hợp" : "Chưa có video. Hãy chạy đồng bộ kênh trước."}</div>}</div>}
  </div>;
}
