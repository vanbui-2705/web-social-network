"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Eye, Heart, MessageCircle, Play, Share2, Users } from "lucide-react";
import { api, apiMessage } from "@/lib/api";
import { useAuthStore } from "@/store/auth-store";
import type { Overview, TimePoint, Video } from "@/types/api";

const number = new Intl.NumberFormat("vi-VN", { notation: "compact", maximumFractionDigits: 1 });

export default function Dashboard() {
  const channelId = useAuthStore((s) => s.activeChannelId);
  const enabled = Boolean(channelId);
  const overview = useQuery({ queryKey: ["channel-data", channelId, "overview"], enabled, queryFn: async () => (await api.get<Overview>("/analytics/overview", { params: { channel_id: channelId } })).data });
  const series = useQuery({ queryKey: ["channel-data", channelId, "series"], enabled, queryFn: async () => (await api.get<{items: TimePoint[]}>("/analytics/timeseries", { params: { channel_id: channelId } })).data.items });
  const top = useQuery({ queryKey: ["channel-data", channelId, "top"], enabled, queryFn: async () => (await api.get<{items: Video[]}>("/analytics/top-content", { params: { channel_id: channelId } })).data.items });
  if (!channelId) return <PageState title="Chọn một kênh" body="Dashboard sẽ tải dữ liệu ngay khi kênh hoạt động được chọn."/>;
  if (overview.isLoading || series.isLoading || top.isLoading) return <PageState loading title="Đang tổng hợp dữ liệu" body="Đọc snapshot mới nhất từ PostgreSQL…"/>;
  const error = overview.error || series.error || top.error;
  if (error) return <PageState title="Không tải được dashboard" body={apiMessage(error)} action={() => { void overview.refetch(); void series.refetch(); void top.refetch(); }}/>
  const cards = [
    ["Lượt xem", overview.data?.views, Eye], ["Lượt thích", overview.data?.likes, Heart],
    ["Bình luận", overview.data?.comments, MessageCircle], ["Chia sẻ", overview.data?.shares, Share2],
    ["Follower", overview.data?.followers, Users],
  ] as const;
  return <div className="dashboard-page">
    <div className="page-heading"><div><span className="eyebrow">Tổng quan hiệu suất</span><h1>Dashboard</h1></div><span className="live-pill"><i/> Dữ liệu đã đồng bộ</span></div>
    <div className="grid-cards">{cards.map(([label, value, Icon]) => <div key={label} className="glass-panel stat-card"><div className="stat-header"><span>{label}</span><Icon size={17}/></div><div className="stat-value">{value == null ? "—" : number.format(value)}</div></div>)}</div>
    <div className="dashboard-grid">
      <section className="glass-panel data-panel"><div className="panel-heading"><div><span className="eyebrow">Xu hướng</span><h2>Lượt xem theo ngày</h2></div></div>
        {series.data?.length ? <div className="chart-wrap"><ResponsiveContainer width="100%" height="100%"><AreaChart data={series.data}><defs><linearGradient id="viewsFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="var(--accent-color)" stopOpacity={.42}/><stop offset="1" stopColor="var(--accent-color)" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="rgba(255,255,255,.06)" vertical={false}/><XAxis dataKey="date" stroke="var(--text-secondary)" axisLine={false} tickLine={false}/><YAxis stroke="var(--text-secondary)" axisLine={false} tickLine={false} tickFormatter={(v) => number.format(v)}/><Tooltip contentStyle={{background:"#171a20",border:"1px solid var(--border-color)",borderRadius:10}}/><Area type="monotone" dataKey="views" stroke="var(--accent-color)" strokeWidth={2} fill="url(#viewsFill)"/></AreaChart></ResponsiveContainer></div> : <Empty label="Chưa có snapshot để vẽ biểu đồ"/>}
      </section>
      <section className="glass-panel data-panel"><div className="panel-heading"><div><span className="eyebrow">Nội dung</span><h2>Video nổi bật</h2></div><Link href="/videos">Xem tất cả</Link></div>
        <div className="top-list">{top.data?.length ? top.data.map((video, index) => <Link href={`/videos/${video.id}`} className="top-video" key={video.id}><span className="rank">{String(index + 1).padStart(2,"0")}</span><div className="video-thumb">{video.cover_url ? <img src={video.cover_url} alt=""/> : <Play size={16}/>}</div><div><strong>{video.description || "Video không có mô tả"}</strong><span>{number.format(video.stats?.views ?? 0)} lượt xem</span></div></Link>) : <Empty label="Chưa có video đã đồng bộ"/>}</div>
      </section>
    </div>
  </div>;
}

function Empty({ label }: { label: string }) { return <div className="empty-state">{label}</div>; }
function PageState({ title, body, loading, action }: { title: string; body: string; loading?: boolean; action?: () => void }) { return <div className="page-state glass-panel">{loading && <div className="spinner"/>}<h1>{title}</h1><p>{body}</p>{action && <button className="btn-primary" onClick={action}>Thử lại</button>}</div>; }
