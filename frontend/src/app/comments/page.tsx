"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, Bot, MessageCircle, Send, Sparkles, Trash2 } from "lucide-react";
import { api, apiMessage } from "@/lib/api";
import { useAuthStore } from "@/store/auth-store";

type Comment={id:string;platform:string;text:string;author_username:string;created_at:string;is_flagged:boolean;classification:{category:string;summary:string|null}|null;replies:{id:string;text:string;status:string}[]};

export default function CommentsPage(){
 const channelId=useAuthStore(s=>s.activeChannelId);const qc=useQueryClient();const [drafts,setDrafts]=useState<Record<string,string>>({});const [suggestions,setSuggestions]=useState<Record<string,string[]>>({});const [flagged,setFlagged]=useState(false);
 const query=useQuery({queryKey:["comments",channelId,flagged],enabled:!!channelId,queryFn:async()=>(await api.get<{items:Comment[]}>("/comments",{params:{channel_id:channelId,flagged:flagged||undefined}})).data.items});
 const reply=useMutation({mutationFn:({id,text}:{id:string;text:string})=>api.post(`/comments/${id}/replies`,{text}),onSuccess:(_,v)=>{setDrafts(d=>({...d,[v.id]:""}));void qc.invalidateQueries({queryKey:["comments"]})}});
 const remove=useMutation({mutationFn:(id:string)=>api.delete(`/comments/${id}`),onSuccess:()=>void qc.invalidateQueries({queryKey:["comments"]})});
 const suggest=useMutation({mutationFn:async(id:string)=>({id,data:(await api.post<{suggestions:string[]}>("/ai/comment-suggestions",{comment_id:id})).data}),onSuccess:({id,data})=>setSuggestions(s=>({...s,[id]:data.suggestions}))});
 const classify=useMutation({mutationFn:(id:string)=>api.post("/ai/classifications",{comment_id:id}),onSuccess:()=>void qc.invalidateQueries({queryKey:["comments"]})});
 const actionError=reply.error||remove.error||suggest.error||classify.error;
 return <div><div className="page-heading"><div><span className="eyebrow">HỘP THƯ TƯƠNG TÁC</span><h1>Bình luận</h1><p>Đọc, phân loại và duyệt phản hồi trước khi gửi sang provider.</p></div><button className="secondary-button" onClick={()=>setFlagged(v=>!v)}><AlertTriangle size={17}/>{flagged?"Hiện tất cả":"Chỉ cần chú ý"}</button></div>
 {!channelId?<div className="page-state glass-panel"><h2>Chọn một channel trước</h2></div>:query.isLoading?<div className="page-state glass-panel"><div className="spinner"/></div>:query.error?<div className="page-state glass-panel"><h2>Không tải được bình luận</h2><p>{apiMessage(query.error)}</p></div>:<div className="content-list">{query.data?.length?query.data.map(item=><article key={item.id} className="glass-panel content-row"><div className="channel-avatar">{item.author_username.slice(0,1).toUpperCase()}</div><div className="content-main"><div className="content-title"><strong>@{item.author_username}</strong><span className="platform-label">{item.platform}</span>{item.classification&&<span className="status-chip paused">{item.classification.category}</span>}<time>{new Date(item.created_at).toLocaleString("vi-VN")}</time></div><p>{item.text}</p>{item.replies.map(x=><div className="success-banner" key={x.id}><MessageCircle size={15}/>{x.text} · {x.status}</div>)}
 {suggestions[item.id]?.length>0&&<div className="suggestion-stack"><span><Sparkles size={14}/> Gợi ý cần duyệt</span>{suggestions[item.id].map(text=><button key={text} onClick={()=>setDrafts(d=>({...d,[item.id]:text}))}>{text}</button>)}</div>}
 <div className="comment-tools"><button className="secondary-button" disabled={suggest.isPending} onClick={()=>suggest.mutate(item.id)}><Bot size={15}/>Gợi ý AI</button><button className="secondary-button" disabled={classify.isPending} onClick={()=>classify.mutate(item.id)}><Sparkles size={15}/>Phân loại</button></div>
 <div className="reply-line"><input value={drafts[item.id]??""} onChange={e=>setDrafts(d=>({...d,[item.id]:e.target.value}))} placeholder="Viết phản hồi…"/><button className="btn-primary" disabled={!drafts[item.id]?.trim()||reply.isPending} onClick={()=>reply.mutate({id:item.id,text:drafts[item.id]})}><Send size={16}/></button><button className="icon-button" aria-label="Xóa bình luận" onClick={()=>remove.mutate(item.id)}><Trash2 size={16}/></button></div></div></article>):<div className="page-state glass-panel"><MessageCircle/><h2>Chưa có bình luận</h2><p>Đồng bộ channel để lấy dữ liệu được provider hỗ trợ.</p></div>}</div>}
 {actionError&&<div className="channel-error sticky-error">{apiMessage(actionError)}</div>}</div>;
}
