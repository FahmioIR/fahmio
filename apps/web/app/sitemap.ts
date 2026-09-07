import type { MetadataRoute } from "next";

export const dynamic = "force-static";

const publicSearchRoutes = [
  "",
  "/grade1",
  "/curriculum",
  "/how-it-works",
  "/how-it-works/student",
  "/how-it-works/teacher",
  "/capabilities",
  "/for-students",
  "/for-teachers",
  "/learning-trust",
  "/knowledge",
  "/knowledge/adaptive-learning-system",
] as const;

export default function sitemap(): MetadataRoute.Sitemap {
  const now = new Date();

  return publicSearchRoutes.map((route) => ({
    url: `https://fahmio.ir${route || "/"}`,
    lastModified: now,
    changeFrequency: route === "" ? "weekly" : "monthly",
    priority:
      route === ""
        ? 1
        : route === "/curriculum" ||
            route === "/grade1" ||
            route === "/for-students" ||
            route === "/for-teachers"
          ? 0.9
          : 0.8,
  }));
}
