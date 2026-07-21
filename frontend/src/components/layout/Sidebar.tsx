"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, Smartphone, Video, MessageCircle, Mail, Users, BarChart3, Settings, LogOut, AtSign } from "lucide-react";
import { useAuthStore } from "@/store/auth-store";

export function Sidebar() {
  const pathname = usePathname();
  const user = useAuthStore((s) => s.user);
  const logout = useAuthStore((s) => s.logout);

  const navItems = [
    { name: "Dashboard", href: "/", icon: LayoutDashboard },
    { name: "Channels", href: "/channels", icon: Smartphone },
    { name: "Videos", href: "/videos", icon: Video },
    { name: "Threads", href: "/threads", icon: AtSign },
    { name: "Comments", href: "/comments", icon: MessageCircle },
    { name: "Messages", href: "/messages", icon: Mail },
    { name: "Followers", href: "/followers", icon: Users },
    { name: "Reports", href: "/reports", icon: BarChart3 },
    { name: "Settings", href: "/settings", icon: Settings },
  ];

  return (
    <aside className="sidebar glass-panel" style={{ width: 'var(--sidebar-width)', borderRadius: 0, borderTop: 'none', borderBottom: 'none', borderLeft: 'none', display: 'flex', flexDirection: 'column' }}>
      <div style={{ padding: '24px', display: 'flex', alignItems: 'center', gap: '12px', borderBottom: '1px solid var(--border-color)' }}>
        <div style={{ width: '32px', height: '32px', borderRadius: '8px', background: 'var(--accent-color)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold', color: 'white' }}>
          SM
        </div>
        <h2 style={{ margin: 0, fontSize: '18px' }}>Social Manager</h2>
      </div>

      <nav style={{ padding: '24px 12px', display: 'flex', flexDirection: 'column', gap: '8px', flex: 1 }}>
        {navItems.map((item) => {
          const isActive = pathname === item.href;
          const Icon = item.icon;

          return (
            <Link key={item.name} href={item.href} style={{ textDecoration: 'none' }}>
              <div
                className="hover-scale"
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  padding: '12px 16px',
                  borderRadius: '12px',
                  color: isActive ? 'white' : 'var(--text-secondary)',
                  background: isActive ? 'rgba(99, 102, 241, 0.15)' : 'transparent',
                  borderLeft: isActive ? '3px solid var(--accent-color)' : '3px solid transparent',
                  fontWeight: isActive ? 600 : 500,
                }}
              >
                <Icon size={20} color={isActive ? 'var(--accent-color)' : 'currentColor'} />
                {item.name}
              </div>
            </Link>
          );
        })}
      </nav>

      <div style={{ padding: '24px', borderTop: '1px solid var(--border-color)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ width: '40px', height: '40px', borderRadius: '50%', background: '#333', overflow: 'hidden' }}>
            <div className="avatar-fallback">{(user?.full_name || user?.email || "U").slice(0, 1).toUpperCase()}</div>
          </div>
          <div>
            <div style={{ fontWeight: 600, fontSize: '14px' }}>{user?.full_name || user?.email}</div>
            <div style={{ color: 'var(--text-secondary)', fontSize: '12px', textTransform: 'capitalize' }}>{user?.role}</div>
          </div>
        </div>
        <button className="sidebar-logout" onClick={() => void logout()}><LogOut size={16}/> Đăng xuất</button>
      </div>
    </aside>
  );
}
