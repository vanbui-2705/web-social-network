"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Heart, MessageCircle, Quote, Repeat2 } from "lucide-react";
import { api, apiMessage } from "@/lib/api";
import { useAuthStore } from "@/store/auth-store";

type Post={id:string;platform_id:string;text:string|null;media_urls:string[];created_at:string;stats:{views:number|null;likes:number;replies:number;reposts:number;quotes:number|null;shares:number|null}|null};
const num=new Intl.NumberFormat("vi-VN",{notation:"compact",maximumFractionDigits:1});

export default function ThreadsPage(){
 const channelId=useAuthStore(s=>s.activeChannelId); const posts=useQuery({queryKey:["channel-data",channelId,"threads"],enabled:Boolean(channelId),queryFn:async()=>(await api.get<{items:Post[]}>("/threads",{params:{channel_id:channelId}})).data.items});
 if(!channelId)return <div className="page-state glass-panel"><h2>Chọn kênh Threads</h2><p>Danh sách bài đăng sẽ xuất hiện tại đây.</p></div>;
 if(posts.isLoading)return <div className="page-state glass-panel"><div className="spinner"/><p>Đang tải bài Threads…</p></div>;
 if(posts.error)return <div className="page-state glass-panel"><h2>Không tải được Threads</h2><p>{apiMessage(posts.error)}</p></div>;
 return <div><div className="page-heading"><div><span className="eyebrow">Nội dung Threads</span><h1>Threads</h1><p>Bài đăng và insight lấy từ Threads API chính thức.</p></div></div><div className="thread-grid">{posts.data?.length?posts.data.map(post=><Link className="glass-panel thread-card" href={`/threads/${post.id}`} key={post.id}><div className="thread-card-top"><span>{new Date(post.created_at).toLocaleString("vi-VN")}</span><span>#{post.platform_id.slice(-8)}</span></div><p className="thread-copy">{post.text||"Bài đăng không có nội dung chữ"}</p>{post.media_urls[0]&&<img className="thread-media" src={post.media_urls[0]} alt=""/>}<div className="thread-metrics"><span><Heart size={15}/>{num.format(post.stats?.likes??0)}</span><span><MessageCircle size={15}/>{num.format(post.stats?.replies??0)}</span><span><Repeat2 size={15}/>{num.format(post.stats?.reposts??0)}</span><span><Quote size={15}/>{num.format(post.stats?.quotes??0)}</span></div></Link>):<div className="connect-empty glass-panel"><h2>Chưa có bài Threads</h2><p>Chạy đồng bộ sau khi kết nối tài khoản Threads.</p></div>}</div></div>;
}
