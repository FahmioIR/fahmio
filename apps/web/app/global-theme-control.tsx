"use client";

import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

type Theme = "light" | "dark";
const STORAGE_KEY = "fahmio-theme";

function resolveInitialTheme(): Theme {
  if (typeof window === "undefined") return "light";
  const saved = window.localStorage.getItem(STORAGE_KEY);
  if (saved === "dark" || saved === "light") return saved;
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

export default function GlobalThemeControl() {
  const pathname = usePathname();
  const [theme, setTheme] = useState<Theme>("light");

  useEffect(() => {
    const initial = resolveInitialTheme();
    setTheme(initial);
    document.documentElement.dataset.theme = initial;
    document.documentElement.style.colorScheme = initial;
  }, []);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    document.documentElement.style.colorScheme = theme;
    window.localStorage.setItem(STORAGE_KEY, theme);
  }, [theme]);

  if (pathname === "/") return null;

  const dark = theme === "dark";

  return (
    <button
      type="button"
      className="fahmio-global-theme-toggle"
      onClick={() => setTheme(dark ? "light" : "dark")}
      aria-label={dark ? "تغییر به حالت روشن" : "تغییر به حالت تاریک"}
      title={dark ? "حالت روشن" : "حالت تاریک"}
    >
      <span aria-hidden="true" className="fahmio-global-theme-toggle__icon">
        {dark ? "☀" : "◐"}
      </span>
      <span className="fahmio-global-theme-toggle__label">
        {dark ? "روشن" : "تاریک"}
      </span>
    </button>
  );
}
