import { createRuntimeMetadata } from "../seo";

export const metadata = createRuntimeMetadata({
  title: "نمایش محصول فهمیو",
  description: "محیط نمایشی محصول و معماری یادگیری فهمیو.",
  path: "/launch",
});

export default function RuntimeLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
