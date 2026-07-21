"use client";

import { useEffect, useRef } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { RefreshCw } from "lucide-react";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/auth-store";
import type { Channel } from "@/types/api";

export function Navbar() {
  const active = useAuthStore((s) => s.activeChannelId); const setActive = useAuthStore((s) => s.setActiveChannel);
  const qc = useQueryClient();
  const lastHandled = useRef<string | null>(null);
  const channels = useQuery({ queryKey: ["channels"], queryFn: async () => (await api.get<{items: Channel[]}>("/channels")).data.items });
  const choose = async (id: string) => {
    await api.post(`/channels/${id}/activate`); setActive(id);
    await qc.invalidateQueries({ queryKey: ["channel-data"] });
  };
  useEffect(() => { if (!active && channels.data?.[0]) void choose(channels.data[0].id); }, [active, channels.data]);
  const syncStatus = useQuery({
    queryKey: ["sync-status", active], enabled: Boolean(active), refetchInterval: 5000,
    queryFn: async () => (await api.get<{jobs: {id:string;status:string}[]}>(`/channels/${active}/sync-status`)).data,
  });
  const sync = useMutation({ mutationFn: async () => (await api.post(`/channels/${active}/sync`, { resource: "all" }, { headers: { "Idempotency-Key": crypto.randomUUID() } })).data, onSuccess: () => void syncStatus.refetch() });
  const latestJob = syncStatus.data?.jobs[0];
  useEffect(() => { if (latestJob?.status === "done" && latestJob.id !== lastHandled.current) { lastHandled.current = latestJob.id; void qc.invalidateQueries({ queryKey: ["channel-data"] }); } }, [latestJob, qc]);
  const syncing = sync.isPending || latestJob?.status === "queued" || latestJob?.status === "running";
  return <header className="topbar">
    <div><span className="eyebrow">Không gian làm việc</span><strong>Dữ liệu đa kênh</strong></div>
    <div className="channel-control">
      <label htmlFor="channel">Kênh</label>
      <select id="channel" value={active ?? ""} onChange={(e) => void choose(e.target.value)} disabled={channels.isLoading}>
        {!channels.data?.length && <option value="">Chưa có kênh</option>}
        {channels.data?.map((item) => <option key={item.id} value={item.id}>{item.handle} · {item.platform}</option>)}
      </select>
      <button className="sync-button" onClick={() => sync.mutate()} disabled={!active || syncing}>
        <RefreshCw size={16} className={syncing ? "is-spinning" : ""}/>{syncing ? "Đang đồng bộ" : "Đồng bộ"}
      </button>
      <button className="icon-button" onClick={() => channels.refetch()} aria-label="Tải lại danh sách kênh"><RefreshCw size={17}/></button>
    </div>
  </header>;
}
