import { createRuntimeMetadata } from "../seo";

export const metadata = createRuntimeMetadata({
  title: "راهنمای یادگیری",
  description: "محیط اجرایی راهنمای یادگیری فهمیو.",
  path: "/tutor",
});

export default function RuntimeLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
