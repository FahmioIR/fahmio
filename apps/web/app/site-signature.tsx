"use client";

import { useEffect, useState } from "react";
import styles from "./site-signature.module.css";

type SignatureLanguage = "fa" | "en";

function resolveLanguage(): SignatureLanguage {
  if (typeof document === "undefined") {
    return "fa";
  }

  return document.documentElement.lang === "en" ? "en" : "fa";
}

export default function SiteSignature() {
  const [language, setLanguage] = useState<SignatureLanguage>("fa");

  useEffect(() => {
    const sync = () => setLanguage(resolveLanguage());
    sync();

    const observer = new MutationObserver(sync);
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["lang"],
    });

    return () => observer.disconnect();
  }, []);

  const fa = language === "fa";

  return (
    <div className={styles.signature} dir={fa ? "rtl" : "ltr"}>
      <span>
        {fa ? "ساخته‌شده با" : "Built with"}{" "}
        <span className={styles.heart} aria-label={fa ? "عشق" : "love"}>
          ♥
        </span>{" "}
        {fa ? "توسط" : "by"}{" "}
        <a
          className={styles.author}
          href="https://amirmotefaker.ir/"
          target="_blank"
          rel="author noopener noreferrer"
        >
          {fa ? "امیر متفکر" : "Amir Motefaker"}
        </a>
        <span className={styles.separator}>•</span>
        <a className={styles.product} href="https://fahmio.ir/">
          {fa ? "فهمیو" : "Fahmio"}
        </a>
      </span>
    </div>
  );
}
