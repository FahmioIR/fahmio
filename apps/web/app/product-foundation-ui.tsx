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

  return { language, setLanguage: setLanguageState };
}

export function ProductHeader({
  language,
  setLanguage,
}: {
  language: ProductLanguage;
  setLanguage: (language: ProductLanguage) => void;
}) {
  const fa = language === "fa";

  const navItems = fa
    ? [
        ["فهمیو چطور کار می‌کند", "/how-it-works"],
        ["قابلیت‌ها", "/capabilities"],
        ["پایه‌ها و دروس", "/curriculum"],
        ["اعتماد آموزشی", "/learning-trust"],
        ["پایگاه دانش", "/knowledge"],
      ]
    : [
        ["How Fahmio works", "/how-it-works"],
        ["Capabilities", "/capabilities"],
        ["Grades & curriculum", "/curriculum"],
        ["Learning trust", "/learning-trust"],
        ["Knowledge base", "/knowledge"],
      ];

  return (
    <header className={styles.header}>
      <a className={styles.brand} href="/">
        <Image
          src="/brand/fahmio-icon-192.png"
          alt={fa ? "نشان فهمیو" : "Fahmio mark"}
          width={44}
          height={44}
          priority
        />
        <span>
          <strong>{fa ? "فهمیو" : "Fahmio"}</strong>
          <small>{fa ? "سیستم یادگیری تطبیقی" : "Adaptive Learning System"}</small>
        </span>
      </a>

      <nav className={styles.nav} aria-label={fa ? "ناوبری محصول" : "Product navigation"}>
        {navItems.map(([label, href]) => (
          <a href={href} key={href}>{label}</a>
        ))}
      </nav>

      <div className={styles.headerActions}>
        <a className={styles.roleHeaderLink} href="/for-students">
          {fa ? "دانش‌آموز" : "Student"}
        </a>
        <a className={styles.roleHeaderLink} href="/for-teachers">
          {fa ? "معلم" : "Teacher"}
        </a>
        <button
          className={styles.languageButton}
          type="button"
          onClick={() => setLanguage(fa ? "en" : "fa")}
          aria-label={fa ? "تغییر زبان به انگلیسی" : "Switch language to Persian"}
        >
          <span aria-hidden="true">◎</span>
          <strong>{fa ? "انگلیسی" : "Persian"}</strong>
        </button>
        <a className={styles.loginButton} href="/login">
          {fa ? "ورود" : "Sign in"}
        </a>
      </div>
    </header>
  );
}

export function ProductFooter({ language }: { language: ProductLanguage }) {
  const fa = language === "fa";

  return (
    <footer className={styles.footer}>
      <div className={styles.footerBrand}>
        <div className={styles.footerBrandTitle}>
          <Image src="/brand/fahmio-icon-192.png" alt="" width={42} height={42} />
          <div>
            <strong>{fa ? "فهمیو" : "Fahmio"}</strong>
            <span>{fa ? "سیستم یادگیری تطبیقی" : "Adaptive Learning System"}</span>
          </div>
        </div>
        <p>
          {fa
            ? "یادگیری تطبیقی مبتنی بر برنامهٔ درسی، شواهد مهارتی و نظارت انسانی."
            : "Adaptive learning grounded in curriculum, skill evidence and human oversight."}
        </p>
      </div>

      <div className={styles.footerLinks}>
        <div>
          <strong>{fa ? "محصول" : "Product"}</strong>
          <a href="/for-students">{fa ? "برای دانش‌آموز" : "For students"}</a>
          <a href="/for-teachers">{fa ? "برای معلم" : "For teachers"}</a>
          <a href="/curriculum">{fa ? "پایه‌ها و دروس" : "Grades & curriculum"}</a>
        </div>
        <div>
          <strong>{fa ? "شناخت فهمیو" : "Discover Fahmio"}</strong>
          <a href="/how-it-works">{fa ? "فهمیو چطور کار می‌کند" : "How Fahmio works"}</a>
          <a href="/capabilities">{fa ? "قابلیت‌ها" : "Capabilities"}</a>
          <a href="/learning-trust">{fa ? "اعتماد آموزشی" : "Learning trust"}</a>
        </div>
        <div>
          <strong>{fa ? "محتوا" : "Content"}</strong>
          <a href="/knowledge">{fa ? "پایگاه دانش" : "Knowledge base"}</a>
          <a href="/knowledge/adaptive-learning-system">
            {fa ? "سیستم یادگیری تطبیقی" : "Adaptive learning systems"}
          </a>
          <a href="/practice">{fa ? "تمرین تطبیقی" : "Adaptive practice"}</a>
        </div>
      </div>

      <div className={styles.footerBottom}>
        <span>{fa ? "© ۲۰۲۶ فهمیو" : "© 2026 Fahmio"}</span>
        <span>
          {fa
            ? "تصمیم‌های آموزشی پرریسک باید تحت نظارت انسان باقی بمانند."
            : "High-stakes educational decisions remain human-led."}
        </span>
      </div>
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
        ? fa ? "محتوای فعال" : "Active content"
        : fa ? "ساختار آماده • محتوا در حال تدوین" : "Structure ready • content pending"}
    </span>
  );
}
