import { createPageMetadata } from "../../seo";

export const metadata = createPageMetadata({
  title: "فهمیو برای معلم چگونه کار می‌کند؟",
  description: "مسیر معلم در فهمیو؛ مشاهدهٔ شواهد مهارتی و حفظ کنترل انسانی بر تصمیم آموزشی.",
  path: "/how-it-works/teacher",
});

export default function SeoLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
