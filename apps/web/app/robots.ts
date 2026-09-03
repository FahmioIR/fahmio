import type { MetadataRoute } from "next";

export const dynamic = "force-static";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: "/",
      disallow: [
        "/login",
        "/student",
        "/teacher",
        "/teacher/review",
        "/learn",
        "/practice",
        "/tutor",
        "/launch",
      ],
    },
    sitemap: "https://fahmio.ir/sitemap.xml",
    host: "https://fahmio.ir",
  };
}
