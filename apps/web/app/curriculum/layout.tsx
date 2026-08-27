import { createPageMetadata } from "../seo";

export const metadata = createPageMetadata({
  title: "برنامه درسی و گراف مهارت‌های فهمیو",
  description: "ساختار برنامه درسی فهمیو، کتاب‌های رسمی، مهارت‌ها، پیش‌نیازها و محتوای آموزشی مورد استفاده در موتور یادگیری تطبیقی.",
  path: "/curriculum",
});

export default function SeoLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
