import { createPageMetadata } from "../seo";

export const metadata = createPageMetadata({
  title: "قابلیت‌های سیستم یادگیری تطبیقی",
  description: "قابلیت‌های فهمیو برای یادگیری تطبیقی: گراف برنامه درسی، ارزیابی تشخیصی، مدل دانش‌آموز، ثبت شواهد یادگیری و انتخاب هوشمند قدم بعدی.",
  path: "/capabilities",
});

export default function SeoLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
