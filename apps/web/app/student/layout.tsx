import { createRuntimeMetadata } from "../seo";

export const metadata = createRuntimeMetadata({
  title: "مسیر دانش‌آموز",
  description: "محیط نقش‌محور دانش‌آموز برای ورود به تجربهٔ یادگیری فهمیو.",
  path: "/student",
});

export default function RuntimeLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
