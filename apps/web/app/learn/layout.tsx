import { createRuntimeMetadata } from "../seo";

export const metadata = createRuntimeMetadata({
  title: "تجربهٔ یادگیری",
  description: "محیط اجرایی یادگیری و ارزیابی تطبیقی فهمیو.",
  path: "/learn",
});

export default function RuntimeLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
