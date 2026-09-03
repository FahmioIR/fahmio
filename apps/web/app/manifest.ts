import type { MetadataRoute } from "next";

export const dynamic = "force-static";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "فهمیو — یادگیری متناسب با هر دانش‌آموز",
    short_name: "فهمیو",
    description:
      "سیستم یادگیری تطبیقی مبتنی بر هوش مصنوعی برای تشخیص مهارت و پیشنهاد قدم بعدی متناسب با هر دانش‌آموز.",
    start_url: "/",
    display: "standalone",
    background_color: "#ffffff",
    theme_color: "#0D1B3D",
    lang: "fa",
    dir: "rtl",
    icons: [
      {
        src: "/brand/fahmio-icon-192.png",
        sizes: "192x192",
        type: "image/png",
      },
      {
        src: "/brand/fahmio-icon-512.png",
        sizes: "512x512",
        type: "image/png",
      },
    ],
  };
}
