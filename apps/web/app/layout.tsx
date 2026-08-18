import type { Metadata } from "next";
import "@fontsource-variable/vazirmatn/wght.css";
import "./globals.css";

export const metadata: Metadata = {
  title: "فهمیو | Fahmio — سیستم یادگیری تطبیقی",
  description:
    "فهمیو یک سیستم یادگیری تطبیقی فارسی‌محور برای تشخیص مهارت، مدل‌سازی وضعیت یادگیری و پیشنهاد قدم بعدی هر دانش‌آموز است.",
  applicationName: "Fahmio",
  keywords: [
    "Fahmio",
    "فهمیو",
    "سیستم یادگیری تطبیقی",
    "Adaptive Learning",
    "EdTech",
    "یادگیری شخصی‌سازی‌شده"
  ]
};

export default function RootLayout({
  children
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="fa" dir="rtl">
      <body>{children}</body>
    </html>
  );
}
