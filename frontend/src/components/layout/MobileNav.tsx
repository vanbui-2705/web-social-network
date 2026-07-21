"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, MessageCircle, Video, Menu } from "lucide-react";

const items = [
  { href: "/", label: "Tổng quan", icon: LayoutDashboard },
  { href: "/videos", label: "Video", icon: Video },
  { href: "/comments", label: "Bình luận", icon: MessageCircle },
  { href: "/settings", label: "Cài đặt", icon: Menu },
];

export function MobileNav() {
  const pathname = usePathname();
  return <nav className="mobile-nav" aria-label="Điều hướng mobile">{items.map(({ href, label, icon: Icon }) => {
    const active = pathname === href || (href !== "/" && pathname.startsWith(href));
    return <Link key={href} href={href} className={active ? "active" : ""}><Icon size={19}/><span>{label}</span></Link>;
  })}</nav>;
}
