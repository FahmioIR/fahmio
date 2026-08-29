import { createRuntimeMetadata } from "../seo";

export const metadata = createRuntimeMetadata({
  title: "محیط معلم فهمیو",
  description: "محیط نقش‌محور و ابزارهای بازبینی معلم در فهمیو.",
  path: "/teacher",
});

export default function RuntimeLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
