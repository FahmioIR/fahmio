import type { MetadataRoute } from "next";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: "/"
    },
    sitemap: "https://fahmio.ir/sitemap.xml",
    host: "https://fahmio.ir"
  };
}
