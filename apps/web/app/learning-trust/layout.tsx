import { createPageMetadata } from "../seo";

export const metadata = createPageMetadata({
  title: "هوش مصنوعی قابل اعتماد در آموزش",
  description: "اصول اعتماد آموزشی در فهمیو؛ شواهد قابل ردیابی، نقش معلم، مرزهای هوش مصنوعی و تصمیم‌گیری توضیح‌پذیر در یادگیری تطبیقی.",
  path: "/learning-trust",
});

export default function SeoLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
