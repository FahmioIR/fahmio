import type { Metadata } from "next";

export const siteUrl = "https://fahmio.ir";
export const siteNameFa = "فهمیو";
export const siteNameEn = "Fahmio";

export const brandTaglineFa = "یادگیری متناسب با هر دانش‌آموز";
export const brandTaglineEn = "Learning that adapts to every learner";

export const brandDescriptorFa =
  "سیستم یادگیری تطبیقی مبتنی بر هوش مصنوعی";

export const brandDescriptorEn =
  "AI-powered Adaptive Learning System";

export const defaultSocialImage = "/brand/fahmio-header-dark.png";

type PageMetadataInput = {
  title: string;
  description: string;
  path: string;
};

export function createPageMetadata({
  title,
  description,
  path,
}: PageMetadataInput): Metadata {
  const canonical = path === "/" ? "/" : path.replace(/\/$/, "");

  return {
    title,
    description,
    alternates: {
      canonical,
    },
    openGraph: {
      type: "website",
      locale: "fa_IR",
      url: canonical,
      siteName: siteNameFa,
      title: `${title} | ${siteNameFa}`,
      description,
      images: [
        {
          url: defaultSocialImage,
          width: 1672,
          height: 941,
          alt: `${siteNameFa} — ${brandDescriptorFa}`,
        },
      ],
    },
    twitter: {
      card: "summary_large_image",
      title: `${title} | ${siteNameFa}`,
      description,
      images: [defaultSocialImage],
    },
  };
}

type RuntimeMetadataInput = {
  title: string;
  description: string;
  path: string;
};

export function createRuntimeMetadata({
  title,
  description,
  path,
}: RuntimeMetadataInput): Metadata {
  const canonical = path === "/" ? "/" : path.replace(/\/$/, "");

  return {
    title,
    description,
    alternates: { canonical },
    robots: {
      index: false,
      follow: false,
      googleBot: {
        index: false,
        follow: false,
        noimageindex: true,
      },
    },
    openGraph: {
      type: "website",
      locale: "fa_IR",
      url: canonical,
      siteName: siteNameFa,
      title: `${title} | ${siteNameFa}`,
      description,
      images: [
        {
          url: defaultSocialImage,
          width: 1672,
          height: 941,
          alt: `${siteNameFa} — ${brandDescriptorFa}`,
        },
      ],
    },
    twitter: {
      card: "summary_large_image",
      title: `${title} | ${siteNameFa}`,
      description,
      images: [defaultSocialImage],
    },
  };
}
