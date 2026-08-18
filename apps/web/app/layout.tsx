import type { Metadata } from "next";
import "@fontsource-variable/vazirmatn/wght.css";
import "./globals.css";
import SiteSignature from "./site-signature";

export const metadata: Metadata = {
  metadataBase: new URL("https://fahmio.ir"),
  title: {
    default: "فهمیو — سیستم یادگیری تطبیقی",
    template: "%s | فهمیو"
  },
  description:
    "فهمیو یک سیستم یادگیری تطبیقی فارسی‌محور برای تشخیص مهارت، مدل‌سازی وضعیت یادگیری و پیشنهاد قدم بعدی هر دانش‌آموز است.",
  applicationName: "فهمیو",
  alternates: {
    canonical: "/"
  },
  openGraph: {
    type: "website",
    locale: "fa_IR",
    url: "https://fahmio.ir/",
    siteName: "فهمیو",
    title: "فهمیو — سیستم یادگیری تطبیقی",
    description:
      "مسیر یادگیری شخصی‌سازی‌شده برای هر دانش‌آموز؛ از تشخیص مهارت تا پیشنهاد قدم بعدی.",
    images: [
      {
        url: "/brand/fahmio-header-dark.png",
        width: 1672,
        height: 941,
        alt: "فهمیو — سیستم یادگیری تطبیقی"
      }
    ]
  },
  twitter: {
    card: "summary_large_image",
    title: "فهمیو — سیستم یادگیری تطبیقی",
    description:
      "مسیر یادگیری شخصی‌سازی‌شده برای هر دانش‌آموز؛ از تشخیص مهارت تا پیشنهاد قدم بعدی.",
    images: ["/brand/fahmio-header-dark.png"]
  },
  icons: {
    icon: [
      {
        url: "/brand/fahmio-icon-192.png",
        sizes: "192x192",
        type: "image/png"
      }
    ],
    apple: [
      {
        url: "/apple-icon.png",
        sizes: "180x180",
        type: "image/png"
      }
    ]
  },
  manifest: "/manifest.webmanifest"
};

const organizationJsonLd = {
  "@context": "https://schema.org",
  "@type": "Organization",
  name: "فهمیو",
  alternateName: "Fahmio",
  url: "https://fahmio.ir/",
  logo: {
    "@type": "ImageObject",
    url: "https://fahmio.ir/brand/fahmio-icon-512.png",
    contentUrl: "https://fahmio.ir/brand/fahmio-icon-512.png",
    width: 512,
    height: 512
  },
  description:
    "فهمیو یک سیستم یادگیری تطبیقی فارسی‌محور برای تشخیص مهارت و پیشنهاد مسیر یادگیری شخصی‌سازی‌شده است."
};

const websiteJsonLd = {
  "@context": "https://schema.org",
  "@type": "WebSite",
  name: "فهمیو",
  alternateName: "Fahmio",
  url: "https://fahmio.ir/"
};
export default function RootLayout({
  children
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="fa" dir="rtl">
      <body>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify([organizationJsonLd, websiteJsonLd])
          }}
        />
        {children}
        <SiteSignature />
      </body>
    </html>
  );
}
