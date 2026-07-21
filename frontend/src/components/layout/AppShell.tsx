"use client";

import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Navbar } from "./Navbar";
import { Sidebar } from "./Sidebar";
import { MobileNav } from "./MobileNav";
import { useAuthStore } from "@/store/auth-store";

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname(); const router = useRouter();
  const status = useAuthStore((s) => s.status); const bootstrap = useAuthStore((s) => s.bootstrap);
  const expire = useAuthStore((s) => s.expire);
  const isAuth = pathname.startsWith("/auth/");
  useEffect(() => { void bootstrap(); }, [bootstrap]);
  useEffect(() => { const handler = () => expire(); window.addEventListener("smm:session-expired", handler); return () => window.removeEventListener("smm:session-expired", handler); }, [expire]);
  useEffect(() => {
    if (status === "anonymous" && !isAuth) router.replace("/auth/login");
    if (status === "authenticated" && isAuth) router.replace("/");
  }, [status, isAuth, router]);
  if (status === "booting") return <div className="app-state"><div className="spinner"/><p>Đang khôi phục phiên làm việc…</p></div>;
  if (isAuth) return <>{children}</>;
  if (status !== "authenticated") return <div className="app-state"><p>Đang chuyển tới đăng nhập…</p></div>;
  return <div className="app-container"><Sidebar/><div className="main-content"><Navbar/><main className="page-content">{children}</main><MobileNav/></div></div>;
}
