import { createPageMetadata } from "../seo";

export const metadata = createPageMetadata({
  title: "یادگیری شخصی‌سازی‌شده برای دانش‌آموزان",
  description: "فهمیو وضعیت یادگیری هر دانش‌آموز را از روی مهارت‌ها، پاسخ‌ها و شواهد آموزشی مدل می‌کند تا تمرین، مرور یا قدم بعدی متناسب پیشنهاد شود.",
  path: "/for-students",
});

export default function SeoLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
