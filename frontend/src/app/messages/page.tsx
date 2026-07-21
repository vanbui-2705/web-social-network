"use client";

import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bot, Inbox, Send, Sparkles } from "lucide-react";
import { api, apiMessage } from "@/lib/api";
import { useAuthStore } from "@/store/auth-store";

type Conversation={id:string;participant_name:string|null;participant_uid:string;last_message_at:string|null;unread_count:number;platform:string};
type Message={id:string;direction:"inbound"|"outbound";text:string|null;created_at:string};

export default function MessagesPage(){
 const channelId=useAuthStore(s=>s.activeChannelId);const qc=useQueryClient();const [selected,setSelected]=useState<string|null>(null);const [draft,setDraft]=useState("");const [suggestions,setSuggestions]=useState<string[]>([]);const [summary,setSummary]=useState("");
 const conversations=useQuery({queryKey:["conversations",channelId],enabled:!!channelId,queryFn:async()=>(await api.get<{items:Conversation[]}>("/messages/conversations",{params:{channel_id:channelId}})).data.items});
 useEffect(()=>{if(!selected&&conversations.data?.[0])setSelected(conversations.data[0].id)},[conversations.data,selected]);
 const messages=useQuery({queryKey:["messages",selected],enabled:!!selected,queryFn:async()=>(await api.get<{items:Message[]}>(`/messages/conversations/${selected}/messages`)).data.items});
 const read=useMutation({mutationFn:(id:string)=>api.post(`/messages/conversations/${id}/read`),onSuccess:()=>void qc.invalidateQueries({queryKey:["conversations"]})});
 const send=useMutation({mutationFn:()=>api.post(`/messages/conversations/${selected}/messages`,{text:draft})});
 const suggest=useMutation({mutationFn:async()=>await api.post<{suggestions:string[]}>("/ai/conversation-suggestions",{conversation_id:selected}),onSuccess:r=>setSuggestions(r.data.suggestions)});
 const summarize=useMutation({mutationFn:async()=>await api.post<{summary:string}>("/ai/conversation-summaries",{conversation_id:selected}),onSuccess:r=>setSummary(r.data.summary)});
 const current=conversations.data?.find(x=>x.id===selected);const error=send.error||suggest.error||summarize.error;
 const choose=(conversation:Conversation)=>{setSelected(conversation.id);setSuggestions([]);setSummary("");if(conversation.unread_count)read.mutate(conversation.id)};
 return <div><div className="page-heading"><div><span className="eyebrow">HỘP THƯ HỢP NHẤT</span><h1>Tin nhắn</h1><p>Đọc hội thoại và duyệt nội dung AI; provider không hỗ trợ gửi DM sẽ trả lỗi rõ ràng.</p></div></div>{!channelId?<div className="page-state glass-panel"><h2>Chọn một channel trước</h2></div>:conversations.error?<div className="page-state glass-panel"><h2>Không tải được hội thoại</h2><p>{apiMessage(conversations.error)}</p></div>:<div className="inbox-shell glass-panel"><aside className="conversation-list">{conversations.data?.map(c=><button key={c.id} className={selected===c.id?"active":""} onClick={()=>choose(c)}><div className="channel-avatar">{(c.participant_name||c.participant_uid).slice(0,1).toUpperCase()}</div><span><strong>{c.participant_name||c.participant_uid}</strong><small>{c.platform} · {c.unread_count} chưa đọc</small></span></button>)}{!conversations.isLoading&&!conversations.data?.length&&<div className="page-state"><Inbox/><p>Chưa có hội thoại</p></div>}</aside><section className="chat-panel">{current?<><header><strong>{current.participant_name||current.participant_uid}</strong><span className="platform-label">{current.platform}</span><div className="chat-ai-actions"><button onClick={()=>summarize.mutate()}><Sparkles size={14}/>Tóm tắt</button><button onClick={()=>suggest.mutate()}><Bot size={14}/>Gợi ý</button></div></header>{summary&&<div className="conversation-summary"><Sparkles size={15}/><span>{summary}</span></div>}<div className="message-stream">{messages.data?.map(m=><div key={m.id} className={`message-bubble ${m.direction}`}>{m.text||"[Tệp đính kèm]"}<time>{new Date(m.created_at).toLocaleTimeString("vi-VN")}</time></div>)}</div>{suggestions.length>0&&<div className="suggestion-strip">{suggestions.map(text=><button key={text} onClick={()=>setDraft(text)}>{text}</button>)}</div>}<div className="reply-line"><input value={draft} onChange={e=>setDraft(e.target.value)} placeholder="Nhập tin nhắn…"/><button className="btn-primary" disabled={!draft.trim()} onClick={()=>send.mutate()}><Send size={16}/></button></div>{error&&<div className="channel-error">{apiMessage(error)}</div>}</>:<div className="page-state"><Inbox/><p>Chọn một hội thoại</p></div>}</section></div>}</div>;
}
