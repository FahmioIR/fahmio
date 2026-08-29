import { createPageMetadata } from "../../seo";

export const metadata = createPageMetadata({
  title: "فهمیو برای دانش‌آموز چگونه کار می‌کند؟",
  description: "مسیر دانش‌آموز در فهمیو؛ از تشخیص نقطهٔ شروع تا انتخاب قدم بعدی.",
  path: "/how-it-works/student",
});

export default function SeoLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
