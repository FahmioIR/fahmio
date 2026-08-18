"use client";

import Image from "next/image";
import { useEffect, useState } from "react";
import type { ProductLanguage } from "./product-foundation-data";
import styles from "./product-foundation.module.css";

export function useProductLanguage() {
  const [language, setLanguageState] = useState<ProductLanguage>("fa");

  useEffect(() => {
    const saved = window.localStorage.getItem("fahmio-product-language");
    const resolved: ProductLanguage = saved === "en" ? "en" : "fa";
    setLanguageState(resolved);
  }, []);

  useEffect(() => {
    document.documentElement.lang = language;
    document.documentElement.dir = language === "fa" ? "rtl" : "ltr";
    window.localStorage.setItem("fahmio-product-language", language);
  }, [language]);

  return {
    language,
    setLanguage: setLanguageState,
  };
}

export function ProductHeader({
  language,
  setLanguage,
}: {
  language: ProductLanguage;
  setLanguage: (language: ProductLanguage) => void;
}) {
  const fa = language === "fa";

  return (
    <header className={styles.header}>
      <a className={styles.brand} href="/">
        <Image
          src="/brand/fahmio-icon-192.png"
          alt={fa ? "نشان فهمیو" : "Fahmio mark"}
          width={46}
          height={46}
          priority
        />
        <span>
          <strong>{fa ? "فهمیو" : "Fahmio"}</strong>
          <small>{fa ? "سیستم یادگیری تطبیقی" : "Adaptive Learning System"}</small>
        </span>
      </a>

      <nav className={styles.nav} aria-label={fa ? "ناوبری محصول" : "Product navigation"}>
        <a href="/how-it-works">{fa ? "فهمیو چطور کار می‌کند" : "How Fahmio works"}</a>
        <a href="/curriculum">{fa ? "پایه‌ها و برنامهٔ درسی" : "Grades & curriculum"}</a>
        <a href="/login">{fa ? "ورود" : "Sign in"}</a>
      </nav>

      <button
        className={styles.languageButton}
        type="button"
        onClick={() => setLanguage(fa ? "en" : "fa")}
      >
        {fa ? "English" : "فارسی"}
      </button>
    </header>
  );
}

export function ProductFooter({ language }: { language: ProductLanguage }) {
  const fa = language === "fa";

  return (
    <footer className={styles.footer}>
      <strong>{fa ? "فهمیو" : "Fahmio"}</strong>
      <span>
        {fa
          ? "یادگیری تطبیقی، مبتنی بر شواهد و با نظارت انسانی"
          : "Adaptive learning, evidence-led and human-review aware"}
      </span>
    </footer>
  );
}

export function StatusPill({
  active,
  language,
}: {
  active: boolean;
  language: ProductLanguage;
}) {
  const fa = language === "fa";

  return (
    <span className={active ? styles.statusActive : styles.statusPlanned}>
      {active
        ? fa
          ? "محتوای فعال"
          : "Active content"
        : fa
          ? "ساختار آماده • محتوا در حال تدوین"
          : "Structure ready • content pending"}
    </span>
  );
}
