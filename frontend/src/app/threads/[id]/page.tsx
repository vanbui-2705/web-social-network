"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft } from "lucide-react";
import { api, apiMessage } from "@/lib/api";

type Detail={id:string;text:string|null;media_urls:string[];created_at:string;stats:{views:number|null;likes:number;replies:number;reposts:number;quotes:number|null;shares:number|null}|null;stats_history:unknown[]};
export default function ThreadDetail({params}:{params:{id:string}}){const post=useQuery({queryKey:["thread",params.id],queryFn:async()=>(await api.get<Detail>(`/threads/${params.id}`)).data});if(post.isLoading)return <div className="page-state glass-panel"><div className="spinner"/></div>;if(post.error)return <div className="page-state glass-panel"><h2>Không tải được bài đăng</h2><p>{apiMessage(post.error)}</p></div>;const p=post.data!;return <div><div className="detail-heading"><Link href="/threads" className="icon-button"><ArrowLeft size={20}/></Link><div><span className="eyebrow">Threads insight</span><h1>Chi tiết bài đăng</h1><p>{new Date(p.created_at).toLocaleString("vi-VN")}</p></div></div><div className="dashboard-grid"><article className="glass-panel data-panel"><p className="thread-detail-copy">{p.text||"Không có nội dung chữ"}</p>{p.media_urls[0]&&<img className="thread-detail-media" src={p.media_urls[0]} alt=""/>}</article><aside className="glass-panel data-panel"><span className="eyebrow">Snapshot mới nhất</span><div className="insight-counts">{Object.entries(p.stats||{}).filter(([key])=>key!=="fetched_at").map(([key,value])=><span key={key}>{key}<strong>{value??"—"}</strong></span>)}</div></aside></div></div>}
