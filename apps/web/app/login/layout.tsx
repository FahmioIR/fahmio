import { createRuntimeMetadata } from "../seo";

export const metadata = createRuntimeMetadata({
  title: "ورود به فهمیو",
  description: "مسیر ورود و انتخاب نقش در تجربهٔ فهمیو.",
  path: "/login",
});

export default function RuntimeLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
