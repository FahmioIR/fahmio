import { createPageMetadata } from "../seo";

export const metadata = createPageMetadata({
  title: "فهمیو برای معلمان و آموزش تطبیقی",
  description: "ابزارهای فهمیو برای مشاهده شواهد یادگیری، تشخیص ضعف مهارتی، بررسی بدفهمی‌ها و پشتیبانی از تصمیم آموزشی معلم.",
  path: "/for-teachers",
});

export default function SeoLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
