"use client";

import { FormEvent, useState } from "react";
import { ArrowRight, LockKeyhole } from "lucide-react";
import { apiMessage } from "@/lib/api";
import { useAuthStore } from "@/store/auth-store";

export default function LoginPage() {
  const [email, setEmail] = useState("demo@example.com"); const [password, setPassword] = useState("Demo123!");
  const [error, setError] = useState(""); const [pending, setPending] = useState(false); const login = useAuthStore((s) => s.login);
  const submit = async (event: FormEvent) => { event.preventDefault(); setPending(true); setError(""); try { await login(email, password); } catch (err) { setError(apiMessage(err)); } finally { setPending(false); } };
  return <main className="login-page"><section className="login-copy"><span className="brand-mark">SM</span><div><span className="eyebrow">Social Media Manager</span><h1>Vận hành dữ liệu kênh<br/>từ một nơi duy nhất.</h1><p>Đăng nhập để đồng bộ và theo dõi hiệu suất nội dung thực tế.</p></div><span className="environment-label">Development workspace</span></section>
    <section className="login-panel"><form className="login-form glass-panel" onSubmit={submit}><div className="login-icon"><LockKeyhole size={20}/></div><div><span className="eyebrow">Truy cập hệ thống</span><h2>Đăng nhập</h2></div><label>Email<input type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" required/></label><label>Mật khẩu<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required/></label>{error && <div className="form-error">{error}</div>}<button className="btn-primary login-submit" disabled={pending}>{pending ? "Đang xác thực…" : <>Tiếp tục <ArrowRight size={17}/></>}</button><p className="form-note">Tài khoản hiển thị sẵn chỉ dành cho môi trường development.</p></form></section>
  </main>;
}
