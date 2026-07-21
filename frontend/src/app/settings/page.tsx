"use client";

import { FormEvent, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bot, Plus, ShieldCheck, UserRoundX } from "lucide-react";
import { api, apiMessage } from "@/lib/api";

type AI={provider:string;model:string;configured:boolean;policy:{auto_send:boolean;max_suggestions:number}};
type Staff={id:string;email:string|null;full_name:string|null;active:boolean;role:string;account_ids:string[]};
type Account={id:string;username:string;platform:string};

export default function SettingsPage(){
 const qc=useQueryClient();const [open,setOpen]=useState(false);const [form,setForm]=useState({email:"",full_name:"",role:"viewer",temporary_password:"",account_ids:[] as string[]});
 const ai=useQuery({queryKey:["ai-settings"],queryFn:async()=>(await api.get<AI>("/ai/settings")).data});
 const staff=useQuery({queryKey:["staff"],queryFn:async()=>(await api.get<{items:Staff[]}>("/staff")).data.items,retry:false});
 const accounts=useQuery({queryKey:["accounts"],queryFn:async()=>(await api.get<{items:Account[]}>("/accounts")).data.items});
 const invite=useMutation({mutationFn:()=>api.post("/staff/invitations",form),onSuccess:()=>{setOpen(false);setForm({email:"",full_name:"",role:"viewer",temporary_password:"",account_ids:[]});void qc.invalidateQueries({queryKey:["staff"]})}});
 const update=useMutation({mutationFn:({id,data}:{id:string;data:object})=>api.patch(`/staff/${id}`,data),onSuccess:()=>void qc.invalidateQueries({queryKey:["staff"]})});
 const disable=useMutation({mutationFn:(id:string)=>api.delete(`/staff/${id}`),onSuccess:()=>void qc.invalidateQueries({queryKey:["staff"]})});
 const submit=(event:FormEvent)=>{event.preventDefault();invite.mutate()};
 return <div><div className="page-heading"><div><span className="eyebrow">VẬN HÀNH</span><h1>Cài đặt</h1><p>Quản lý trạng thái AI, vai trò và phạm vi account của đội ngũ.</p></div>{!staff.error&&<button className="btn-primary" onClick={()=>setOpen(v=>!v)}><Plus size={17}/>Mời nhân sự</button>}</div>
 <div className="settings-grid"><article className="glass-panel settings-card"><Bot/><h2>AI Assistant</h2>{ai.error?<p>{apiMessage(ai.error)}</p>:<dl className="channel-meta"><div><dt>Provider</dt><dd>{ai.data?.provider}</dd></div><div><dt>Model</dt><dd>{ai.data?.model}</dd></div><div><dt>Cấu hình</dt><dd><span className={`status-chip ${ai.data?.configured?"active":"paused"}`}>{ai.data?.configured?"Sẵn sàng":"Thiếu API key"}</span></dd></div><div><dt>Chính sách gửi</dt><dd>Luôn cần người duyệt</dd></div></dl>}</article>
 <article className="glass-panel settings-card"><ShieldCheck/><h2>Nhân sự</h2>{staff.error?<p>Chỉ admin được xem và quản lý nhân sự.</p>:staff.data?.map(x=><div className="staff-row" key={x.id}><span><strong>{x.full_name||x.email}</strong><small>{x.email} · {x.account_ids.length?`${x.account_ids.length} account`:"Toàn bộ account"}</small></span><div className="staff-actions"><select value={x.role} disabled={!x.active||update.isPending||x.role==="admin"} onChange={e=>update.mutate({id:x.id,data:{role:e.target.value}})}><option value="manager">Manager</option><option value="editor">Editor</option><option value="viewer">Viewer</option>{x.role==="admin"&&<option value="admin">Admin</option>}</select>{x.role!=="admin"&&x.active&&<button className="icon-button danger-action" aria-label="Khóa nhân sự" onClick={()=>confirm(`Khóa ${x.email}?`)&&disable.mutate(x.id)}><UserRoundX size={16}/></button>} {!x.active&&<span className="status-chip disconnected">Đã khóa</span>}</div></div>)}</article></div>
 {open&&<form className="glass-panel invite-form" onSubmit={submit}><div><span className="eyebrow">TÀI KHOẢN MỚI</span><h2>Mời nhân sự</h2></div><label>Họ tên<input required value={form.full_name} onChange={e=>setForm({...form,full_name:e.target.value})}/></label><label>Email<input required type="email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})}/></label><label>Mật khẩu tạm<input required minLength={8} type="password" value={form.temporary_password} onChange={e=>setForm({...form,temporary_password:e.target.value})}/></label><label>Vai trò<select value={form.role} onChange={e=>setForm({...form,role:e.target.value})}><option value="manager">Manager</option><option value="editor">Editor</option><option value="viewer">Viewer</option></select></label><fieldset><legend>Account được phép truy cập</legend>{accounts.data?.map(a=><label className="check-row" key={a.id}><input type="checkbox" checked={form.account_ids.includes(a.id)} onChange={e=>setForm({...form,account_ids:e.target.checked?[...form.account_ids,a.id]:form.account_ids.filter(id=>id!==a.id)})}/><span>{a.platform} · @{a.username}</span></label>)}</fieldset><div className="heading-actions"><button type="button" className="secondary-button" onClick={()=>setOpen(false)}>Hủy</button><button className="btn-primary" disabled={invite.isPending}>{invite.isPending?"Đang tạo…":"Tạo tài khoản"}</button></div>{invite.error&&<div className="channel-error">{apiMessage(invite.error)}</div>}</form>}
 </div>;
}
