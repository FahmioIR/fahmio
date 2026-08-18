import type { MetadataRoute } from "next";

const routes = [
  "",
  "/learn",
  "/launch",
  "/practice",
  "/teacher/review",
  "/tutor",
  "/login",
  "/student",
  "/teacher",
  "/curriculum",
  "/how-it-works",
  "/how-it-works/student",
  "/how-it-works/teacher",
  "/capabilities",
  "/for-students",
  "/for-teachers",
  "/learning-trust",
  "/knowledge",
  "/knowledge/adaptive-learning-system"
] as const;

export default function sitemap(): MetadataRoute.Sitemap {
  const now = new Date();

  return routes.map((route) => ({
    url: `https://fahmio.ir${route || "/"}`,
    lastModified: now,
    changeFrequency: route === "" ? "daily" : "weekly",
    priority: route === "" ? 1 : 0.8
  }));
}
