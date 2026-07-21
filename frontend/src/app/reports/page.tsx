"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, FilePlus2, Trash2 } from "lucide-react";
import { api, apiMessage } from "@/lib/api";

type Account={id:string;username:string;platform:string};
type Report={id:string;type:string;format:string;status:string;rows_count:number|null;created_at:string;error:string|null};

export default function ReportsPage(){
 const qc=useQueryClient();const [type,setType]=useState("video");const [format,setFormat]=useState("csv");const [actionError,setActionError]=useState<unknown>(null);
 const accounts=useQuery({queryKey:["accounts"],queryFn:async()=>(await api.get<{items:Account[]}>("/accounts")).data.items});const accountId=accounts.data?.[0]?.id;
 const reports=useQuery({queryKey:["reports"],queryFn:async()=>(await api.get<{items:Report[]}>("/reports")).data.items,refetchInterval:5000});
 const create=useMutation({mutationFn:()=>api.post("/reports",{account_id:accountId,type,format}),onSuccess:()=>void qc.invalidateQueries({queryKey:["reports"]})});
 const remove=useMutation({mutationFn:(id:string)=>api.delete(`/reports/${id}`),onSuccess:()=>void qc.invalidateQueries({queryKey:["reports"]})});
 const download=async(id:string)=>{try{setActionError(null);const response=await api.get(`/reports/${id}/download`,{responseType:"blob"});const url=URL.createObjectURL(response.data);const anchor=document.createElement("a");anchor.href=url;anchor.download=`report-${id}`;anchor.click();URL.revokeObjectURL(url)}catch(error){setActionError(error)}};const errorMessage=create.error||actionError?apiMessage(create.error||actionError):null;
 return <div><div className="page-heading"><div><span className="eyebrow">XUẤT DỮ LIỆU</span><h1>Báo cáo</h1><p>Tạo CSV, XLSX hoặc PDF bằng worker nền.</p></div><div className="heading-actions"><select value={type} onChange={e=>setType(e.target.value)}><option value="video">Video</option><option value="thread">Threads</option><option value="follower">Follower</option></select><select value={format} onChange={e=>setFormat(e.target.value)}><option>csv</option><option>xlsx</option><option>pdf</option></select><button className="btn-primary" disabled={!accountId||create.isPending} onClick={()=>create.mutate()}><FilePlus2 size={17}/>Tạo báo cáo</button></div></div>
 {errorMessage&&<div className="channel-error">{errorMessage}</div>}
 <div className="glass-panel table-card"><table><thead><tr><th>Loại</th><th>Định dạng</th><th>Trạng thái</th><th>Số dòng</th><th>Thao tác</th></tr></thead><tbody>{reports.data?.map(item=><tr key={item.id}><td>{item.type}</td><td>{item.format.toUpperCase()}</td><td><span className={`status-chip ${item.status}`}>{item.status}</span>{item.error&&<small className="report-error">{item.error}</small>}</td><td>{item.rows_count??"—"}</td><td><div className="table-actions">{item.status==="done"&&<button className="icon-button" aria-label="Tải báo cáo" onClick={()=>void download(item.id)}><Download size={16}/></button>}<button className="icon-button danger-action" aria-label="Xóa báo cáo" onClick={()=>confirm("Xóa báo cáo này?")&&remove.mutate(item.id)}><Trash2 size={16}/></button></div></td></tr>)}</tbody></table>{!reports.data?.length&&!reports.isLoading&&<div className="page-state"><p>Chưa có báo cáo.</p></div>}</div></div>;
}
