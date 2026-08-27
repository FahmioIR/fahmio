import { createPageMetadata } from "../seo";

export const metadata = createPageMetadata({
  title: "پایگاه دانش یادگیری تطبیقی و هوش مصنوعی آموزشی",
  description: "مقالات و راهنماهای فهمیو درباره یادگیری تطبیقی، ارزیابی تشخیصی، مدل دانش‌آموز، هوش مصنوعی آموزشی و طراحی سیستم‌های یادگیری.",
  path: "/knowledge",
});

export default function SeoLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
