import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "فهمیو — سیستم یادگیری تطبیقی",
    short_name: "فهمیو",
    description:
      "فهمیو یک سیستم یادگیری تطبیقی فارسی‌محور برای تشخیص مهارت، مدل‌سازی وضعیت یادگیری و پیشنهاد قدم بعدی هر دانش‌آموز است.",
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
        type: "image/png"
      },
      {
        src: "/brand/fahmio-icon-512.png",
        sizes: "512x512",
        type: "image/png"
      }
    ]
  };
}
