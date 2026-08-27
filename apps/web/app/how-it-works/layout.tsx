import { createPageMetadata } from "../seo";

export const metadata = createPageMetadata({
  title: "فهمیو چگونه کار می‌کند؟",
  description: "معماری یادگیری تطبیقی فهمیو را ببینید؛ از برنامه درسی و تشخیص مهارت تا مدل دانش‌آموز، شواهد یادگیری و انتخاب قدم بعدی.",
  path: "/how-it-works",
});

export default function SeoLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
