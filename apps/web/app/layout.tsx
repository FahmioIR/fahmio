import type { Metadata } from "next";
import "@fontsource-variable/vazirmatn/wght.css";
import "./globals.css";
import SiteSignature from "./site-signature";
import GlobalThemeControl from "./global-theme-control";
import {
  brandDescriptorEn,
  brandDescriptorFa,
  brandTaglineEn,
  brandTaglineFa,
} from "./seo";

export const metadata: Metadata = {
  metadataBase: new URL("https://fahmio.ir"),
  title: {
    default: "فهمیو — یادگیری متناسب با هر دانش‌آموز",
    template: "%s | فهمیو",
  },
  description:
    "فهمیو یک سیستم یادگیری تطبیقی مبتنی بر هوش مصنوعی برای تشخیص مهارت، مدل‌سازی وضعیت یادگیری و پیشنهاد قدم بعدی متناسب با هر دانش‌آموز است.",
  applicationName: "فهمیو",
  keywords: [
    "فهمیو",
    "یادگیری تطبیقی",
    "یادگیری شخصی سازی شده",
    "هوش مصنوعی آموزشی",
    "سیستم یادگیری تطبیقی",
    "ارزیابی تشخیصی",
    "مدل دانش آموز",
    "Adaptive Learning",
    "Personalized Learning",
    "Educational AI",
    "AI Tutor",
    "Fahmio",
  ],
  category: "education",
  alternates: {
    canonical: "/",
  },
  openGraph: {
    type: "website",
    locale: "fa_IR",
    url: "https://fahmio.ir/",
    siteName: "فهمیو",
    title: "فهمیو — یادگیری متناسب با هر دانش‌آموز",
    description:
      "سیستم یادگیری تطبیقی مبتنی بر هوش مصنوعی؛ از تشخیص مهارت و مدل دانش‌آموز تا انتخاب قدم بعدی.",
    images: [
      {
        url: "/brand/fahmio-header-dark.png",
        width: 1672,
        height: 941,
        alt: "فهمیو — سیستم یادگیری تطبیقی",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "فهمیو — یادگیری متناسب با هر دانش‌آموز",
    description:
      "سیستم یادگیری تطبیقی مبتنی بر هوش مصنوعی برای مسیر یادگیری متناسب با هر دانش‌آموز.",
    images: ["/brand/fahmio-header-dark.png"],
  },
  icons: {
    icon: [
      {
        url: "/brand/fahmio-icon-192.png",
        sizes: "192x192",
        type: "image/png",
      },
    ],
    apple: [
      {
        url: "/apple-icon.png",
        sizes: "180x180",
        type: "image/png",
      },
    ],
  },
  manifest: "/manifest.webmanifest",
};

const entityGraph = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://fahmio.ir/#organization",
      name: "فهمیو",
      alternateName: "Fahmio",
      url: "https://fahmio.ir/",
      logo: {
        "@type": "ImageObject",
        url: "https://fahmio.ir/brand/fahmio-icon-512.png",
        contentUrl: "https://fahmio.ir/brand/fahmio-icon-512.png",
        width: 512,
        height: 512,
      },
      description: brandDescriptorFa,
    },
    {
      "@type": "WebSite",
      "@id": "https://fahmio.ir/#website",
      name: "فهمیو",
      alternateName: "Fahmio",
      url: "https://fahmio.ir/",
      inLanguage: ["fa-IR", "en"],
      publisher: {
        "@id": "https://fahmio.ir/#organization",
      },
      description: brandTaglineFa,
    },
    {
      "@type": "SoftwareApplication",
      "@id": "https://fahmio.ir/#product",
      name: "فهمیو",
      alternateName: "Fahmio",
      url: "https://fahmio.ir/",
      applicationCategory: "EducationalApplication",
      operatingSystem: "Web",
      inLanguage: ["fa-IR", "en"],
      description:
        "سیستم یادگیری تطبیقی مبتنی بر هوش مصنوعی برای تشخیص مهارت، مدل‌سازی وضعیت یادگیری و انتخاب قدم بعدی متناسب با هر دانش‌آموز.",
      featureList: [
        "Adaptive learning",
        "Diagnostic assessment",
        "Learner modeling",
        "Curriculum skill graph",
        "Learning evidence tracking",
        "Next-step recommendation",
        "Teacher oversight",
      ],
      provider: {
        "@id": "https://fahmio.ir/#organization",
      },
    },
    {
      "@type": "LearningResource",
      "@id": "https://fahmio.ir/#learning-resource",
      name: "فهمیو",
      alternateName: "Fahmio Adaptive Learning Platform",
      url: "https://fahmio.ir/",
      inLanguage: "fa-IR",
      educationalUse: [
        "adaptive learning",
        "diagnostic assessment",
        "personalized practice",
        "teacher review"
      ],
      learningResourceType: [
        "Adaptive learning platform",
        "Diagnostic assessment",
        "Practice system",
        "Teacher support"
      ],
      audience: {
        "@type": "EducationalAudience",
        educationalRole: [
          "student",
          "teacher"
        ]
      },
      provider: {
        "@id": "https://fahmio.ir/#organization"
      },
      isPartOf: {
        "@id": "https://fahmio.ir/#website"
      }
    },    {
      "@type": "DefinedTerm",
      "@id": "https://fahmio.ir/#adaptive-learning",
      name: "یادگیری تطبیقی",
      alternateName: "Adaptive Learning",
      description:
        "رویکردی که مسیر، تمرین یا پشتیبانی آموزشی را بر اساس شواهد مربوط به وضعیت فعلی یادگیرنده تغییر می‌دهد.",
      inDefinedTermSet: {
        "@id": "https://fahmio.ir/#website",
      },
    },
  ],
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="fa" dir="rtl">
      <body>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify(entityGraph),
          }}
        />
        {children}
        <GlobalThemeControl />
        <SiteSignature />
      </body>
    </html>
  );
}
