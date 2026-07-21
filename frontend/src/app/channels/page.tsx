"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSearchParams } from "next/navigation";
import { CheckCircle2, ExternalLink, Pause, Play, Plus, RefreshCw, RotateCcw, Unplug } from "lucide-react";
import { api, apiMessage } from "@/lib/api";
import { useAuthStore } from "@/store/auth-store";
import type { Channel } from "@/types/api";

type Account = { id:string; platform:string; username:string; display_name:string|null; avatar_url:string|null; scopes:string[]; token_expires_at:string|null; last_synced_at:string|null };
type SyncJob={id:string;resource:string;status:string;attempts:number;error_code:string|null;created_at:string};

function SyncStatus({channelId}:{channelId:string}){const qc=useQueryClient();const status=useQuery({queryKey:["sync-status",channelId],queryFn:async()=>(await api.get<{jobs:SyncJob[]}>(`/channels/${channelId}/sync-status`)).data,refetchInterval:q=>q.state.data?.jobs.some(j=>j.status==="queued"||j.status==="running")?2000:10000});const retry=useMutation({mutationFn:(id:string)=>api.post(`/jobs/${id}/retry`),onSuccess:()=>void qc.invalidateQueries({queryKey:["sync-status",channelId]})});const latest=status.data?.jobs[0];if(!latest)return <div className="sync-inline"><span>Chưa có lần đồng bộ nào</span></div>;return <div className="sync-inline"><span className={`status-chip ${latest.status}`}>{latest.status}</span><span>{latest.resource} · {latest.attempts} lần thử</span>{latest.error_code&&<code>{latest.error_code}</code>}{latest.status==="failed"&&<button onClick={()=>retry.mutate(latest.id)} disabled={retry.isPending}><RotateCcw size={14}/>Thử lại</button>}</div>}

export default function ChannelsPage() {
  const qc = useQueryClient(); const params = useSearchParams(); const active = useAuthStore((s) => s.activeChannelId); const setActive = useAuthStore((s) => s.setActiveChannel);
  const channels = useQuery({ queryKey:["channels"], queryFn: async () => (await api.get<{items:Channel[]}>("/channels")).data.items });
  const accounts = useQuery({ queryKey:["accounts"], queryFn: async () => (await api.get<{items:Account[]}>("/accounts")).data.items });
  const refresh = () => { void qc.invalidateQueries({queryKey:["channels"]}); void qc.invalidateQueries({queryKey:["accounts"]}); };
  const update = useMutation({ mutationFn: ({id,data}:{id:string;data:Partial<Channel>}) => api.patch(`/channels/${id}`, data), onSuccess: refresh });
  const sync = useMutation({ mutationFn: (id:string) => api.post(`/channels/${id}/sync`, {resource:"all"}, {headers:{"Idempotency-Key":crypto.randomUUID()}}), onSuccess: refresh });
  const disconnect = useMutation({ mutationFn: (accountId:string) => api.delete(`/accounts/${accountId}`), onSuccess: refresh });
  const connectTikTok = async () => { const {data} = await api.get<{authorize_url:string}>("/auth/tiktok/login"); window.location.assign(data.authorize_url); };
  const connectThreads = async () => { const {data} = await api.get<{authorize_url:string}>("/auth/threads/login"); window.location.assign(data.authorize_url); };
  const choose = async (id:string) => { await api.post(`/channels/${id}/activate`); setActive(id); };
  const error = channels.error || accounts.error;
  return <div><div className="page-heading"><div><span className="eyebrow">Nguồn dữ liệu</span><h1>Channels</h1><p>Kết nối, tạm dừng và theo dõi trạng thái đồng bộ của từng kênh.</p></div><div className="heading-actions"><button className="secondary-button" onClick={() => void connectThreads()}><Plus size={17}/> Threads</button><button className="btn-primary" onClick={() => void connectTikTok()}><Plus size={17}/> TikTok</button></div></div>
    {params.get("connected") && <div className="success-banner"><CheckCircle2 size={18}/> TikTok đã kết nối. Dữ liệu sẽ xuất hiện sau lần đồng bộ đầu tiên.</div>}
    {error ? <div className="page-state glass-panel"><h2>Không tải được channels</h2><p>{apiMessage(error)}</p></div> : channels.isLoading ? <div className="page-state glass-panel"><div className="spinner"/><p>Đang tải channels…</p></div> :
    <div className="channel-grid">{channels.data?.length ? channels.data.map((channel) => {
      const account = accounts.data?.find((item) => item.id === channel.account_id); const paused = channel.status === "paused";
      return <article className={`glass-panel channel-card ${active === channel.id ? "selected" : ""}`} key={channel.id}>
        <div className="channel-card-head"><div className="channel-avatar">{channel.platform.slice(0,1).toUpperCase()}</div><div><span className="platform-label">{channel.platform}</span><h2>{channel.name}</h2><p>{channel.handle}</p></div><span className={`status-chip ${channel.status}`}>{channel.status}</span></div>
        <dl className="channel-meta"><div><dt>Follower</dt><dd>{channel.follower_count?.toLocaleString("vi-VN") ?? "—"}</dd></div><div><dt>Đồng bộ gần nhất</dt><dd>{channel.last_synced_at ? new Date(channel.last_synced_at).toLocaleString("vi-VN") : "Chưa đồng bộ"}</dd></div><div><dt>Token hết hạn</dt><dd>{account?.token_expires_at ? new Date(account.token_expires_at).toLocaleDateString("vi-VN") : "Chưa xác định"}</dd></div></dl>
        {channel.sync_error && <div className="channel-error">{channel.sync_error}</div>}
        <SyncStatus channelId={channel.id}/>
        <div className="channel-actions"><button onClick={() => void choose(channel.id)} disabled={active === channel.id}><CheckCircle2 size={16}/>{active === channel.id ? "Đang sử dụng" : "Chọn kênh"}</button><button onClick={() => sync.mutate(channel.id)} disabled={paused || sync.isPending}><RefreshCw size={16}/> Đồng bộ</button><button onClick={() => update.mutate({id:channel.id,data:{status:paused ? "active" : "paused"}})}>{paused ? <Play size={16}/> : <Pause size={16}/>} {paused ? "Tiếp tục" : "Tạm dừng"}</button><button className="danger-action" onClick={() => { if (confirm(`Ngắt kết nối ${channel.handle}?`)) disconnect.mutate(channel.account_id); }}><Unplug size={16}/> Ngắt</button></div>
      </article>;
    }) : <div className="connect-empty glass-panel"><div className="login-icon"><ExternalLink size={20}/></div><h2>Chưa có kênh được kết nối</h2><p>Kết nối TikTok để bắt đầu đồng bộ video và analytics.</p><button className="btn-primary" onClick={() => void connectTikTok()}>Kết nối TikTok</button></div>}</div>}
  </div>;
}
