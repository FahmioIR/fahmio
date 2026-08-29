import { createRuntimeMetadata } from "../seo";

export const metadata = createRuntimeMetadata({
  title: "تمرین تطبیقی",
  description: "محیط اجرایی تمرین تطبیقی فهمیو.",
  path: "/practice",
});

export default function RuntimeLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
