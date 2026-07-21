import type { Metadata } from "next";
import "./globals.css";
import { Providers } from "@/components/providers";
import { AppShell } from "@/components/layout/AppShell";

export const metadata: Metadata = {
  title: "Social Media Manager",
  description: "Multi-channel social media management",
};

export default function RootLayout({
  children,
}: { children: React.ReactNode }) {
  return (
    <html lang="vi">
      <body>
        <Providers><AppShell>{children}</AppShell></Providers>
      </body>
    </html>
  );
}
