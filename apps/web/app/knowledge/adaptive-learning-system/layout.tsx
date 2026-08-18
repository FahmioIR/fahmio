import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "سیستم یادگیری تطبیقی چیست؟ | پایگاه دانش فهمیو",
  description:
    "راهنمای جامع سیستم یادگیری تطبیقی: تعریف، معماری، مدل دانش‌آموز، ارزیابی تشخیصی، موتور تطبیق، نقش معلم، مزایا، محدودیت‌ها و رویکرد فهمیو.",
  alternates: {
    canonical: "/knowledge/adaptive-learning-system",
  },
  openGraph: {
    title: "سیستم یادگیری تطبیقی چیست؟ | فهمیو",
    description:
      "راهنمای جامع Adaptive Learning برای دانش‌آموز، معلم و طراح محصول آموزشی.",
    url: "/knowledge/adaptive-learning-system",
    type: "article",
  },
};

export default function AdaptiveLearningArticleLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return children;
}
