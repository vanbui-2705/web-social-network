"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { ArrowLeft } from "lucide-react";
import { api, apiMessage } from "@/lib/api";
import type { Video } from "@/types/api";

type Insights = { stats_history: NonNullable<Video["stats"]>[]; audience: {region:string;gender:string;age_group:string;percentage:number}[]; traffic:{source:string;percentage:number}[]; retention:{second:number;percentage:number}[]; keywords:{keyword:string;score:number|null}[] };
const number = new Intl.NumberFormat("vi-VN", { notation: "compact", maximumFractionDigits: 1 });

export default function VideoDetailPage({ params }: { params: { id: string } }) {
  const video = useQuery({ queryKey: ["video", params.id], queryFn: async () => (await api.get<Video>(`/videos/${params.id}`)).data });
  const insights = useQuery({ queryKey: ["video", params.id, "insights"], queryFn: async () => (await api.get<Insights>(`/videos/${params.id}/insights`)).data });
  if (video.isLoading || insights.isLoading) return <div className="page-state glass-panel"><div className="spinner"/><p>Đang tải insight…</p></div>;
  if (video.error || insights.error) return <div className="page-state glass-panel"><h2>Không tải được video</h2><p>{apiMessage(video.error || insights.error)}</p></div>;
  const item = video.data!; const stats = item.stats;
  return <div><div className="detail-heading"><Link href="/videos" className="icon-button"><ArrowLeft size={20}/></Link><div><span className="eyebrow">Chi tiết video</span><h1>{item.description || "Video không có mô tả"}</h1><p>{item.published_at ? new Date(item.published_at).toLocaleString("vi-VN") : "Chưa có ngày đăng"}</p></div></div>
    <div className="grid-cards">{[["Lượt xem",stats?.views],["Lượt thích",stats?.likes],["Bình luận",stats?.comments],["Chia sẻ",stats?.shares],["Tỷ lệ tương tác",stats ? `${stats.engagement_rate.toFixed(2)}%` : null]].map(([label,value]) => <div className="glass-panel stat-card" key={String(label)}><div className="stat-header">{label}</div><div className="stat-value">{typeof value === "number" ? number.format(value) : value ?? "—"}</div></div>)}</div>
    <div className="dashboard-grid"><section className="glass-panel data-panel"><div className="panel-heading"><div><span className="eyebrow">Lịch sử</span><h2>Lượt xem qua các lần đồng bộ</h2></div></div>{insights.data?.stats_history.length ? <div className="chart-wrap"><ResponsiveContainer width="100%" height="100%"><AreaChart data={insights.data.stats_history}><CartesianGrid stroke="rgba(255,255,255,.06)" vertical={false}/><XAxis dataKey="fetched_at" tickFormatter={(v) => new Date(v).toLocaleDateString("vi-VN")} stroke="var(--text-secondary)"/><YAxis stroke="var(--text-secondary)"/><Tooltip contentStyle={{background:"#171a20",border:"1px solid var(--border-color)"}}/><Area dataKey="views" stroke="var(--accent-color)" fill="var(--accent-glow)"/></AreaChart></ResponsiveContainer></div> : <div className="empty-state">Chưa có lịch sử thống kê</div>}</section>
      <section className="glass-panel data-panel"><div className="panel-heading"><div><span className="eyebrow">Khả dụng theo provider</span><h2>Insight nâng cao</h2></div></div><div className="insight-counts"><span>Retention <strong>{insights.data?.retention.length ?? 0}</strong></span><span>Nguồn traffic <strong>{insights.data?.traffic.length ?? 0}</strong></span><span>Nhóm audience <strong>{insights.data?.audience.length ?? 0}</strong></span><span>Từ khóa <strong>{insights.data?.keywords.length ?? 0}</strong></span></div><p className="capability-note">Các chỉ số provider chưa cấp quyền được để trống, không thay bằng dữ liệu giả.</p></section>
    </div></div>;
}
