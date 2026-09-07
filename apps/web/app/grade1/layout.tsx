import { createPageMetadata } from "../seo";

export const metadata = createPageMetadata({
  title: "پایه اول",
  description:
    "وضعیت واقعی آمادگی ریاضی، علوم، قرآن، فارسی و نگارش پایه اول در فهمیو؛ همراه با پوشش مهندسی، ارزیابی و بازبینی انسانی.",
  path: "/grade1",
});

export default function GradeOneLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
