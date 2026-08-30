"use client";


import { useEffect, useMemo, useState } from "react";
import styles from "./homepage.module.css";

type Language = "fa" | "en";
type Theme = "light" | "dark";

const PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹";

function localizedCardIndex(index: number, language: Language): string {
  const value = String(index + 1).padStart(2, "0");

  if (language === "en") {
    return value;
  }

  return value.replace(/[0-9]/g, (digit) => PERSIAN_DIGITS[Number(digit)]);
}

const copy = {
  fa: {
    languageLabel: "انگلیسی",
    themeLight: "حالت روشن",
    themeDark: "حالت تاریک",
    nav: [
      ["فهمیو چطور کار می‌کند", "/how-it-works"],
      ["برنامهٔ درسی", "/curriculum"],
      ["قابلیت‌ها", "/capabilities"],
      ["برای معلم", "/for-teachers"],
      ["اعتماد آموزشی", "/learning-trust"],
      ["پایگاه دانش", "/knowledge"]
    ],
    eyebrow: "فهمیو · سیستم یادگیری تطبیقی",
    heroTitleA: "هر دانش‌آموز،",
    heroTitleB: "مسیر یادگیری خودش را دارد.",
    heroLead:
      "فهمیو وضعیت واقعی یادگیری را از روی مهارت‌ها، پیش‌نیازها، پاسخ‌های تشخیصی و سابقهٔ تلاش‌ها مدل می‌کند تا قدم بعدی یادگیری روشن، شخصی‌سازی‌شده و قابل توضیح باشد.",
    primaryCta: "شروع تجربه یادگیری",
    secondaryCta: "فهمیو چطور کار می‌کند",
    heroNote: "نسخهٔ فعلی با ریاضی پایهٔ هشتم شروع شده و برای توسعهٔ تدریجی دامنه‌های آموزشی طراحی شده است.",
    visualLabel: "سیستم یادگیری تطبیقی",
    visualTitle: "تشخیص → مدل دانش‌آموز → قدم بعدی",
    visualRows: [
      ["تشخیص", "پیدا کردن مهارت و بدفهمی واقعی"],
      ["مدل", "ثبت وضعیت تسلط هر دانش‌آموز"],
      ["تطبیق", "انتخاب قدم بعدی بر اساس شواهد"]
    ],
    stats: [
      ["۹۸", "مهارت مدل‌شده"],
      ["۹۸", "سؤال تشخیصی"],
      ["۷", "لایهٔ معماری یادگیری"],
      ["۲", "نمای دانش‌آموز و معلم"]
    ],
    problemEyebrow: "مسئله",
    problemTitle: "یادگیری فقط یک نمره نیست.",
    problemLead:
      "دو دانش‌آموز با نمرهٔ مشابه ممکن است ضعف‌ها، پیش‌نیازها و قدم‌های بعدی کاملاً متفاوتی داشته باشند.",
    problems: [
      ["نمره، دلیل را نشان نمی‌دهد", "فهمیو پاسخ را به مهارت، پیش‌نیاز و بدفهمی احتمالی وصل می‌کند."],
      ["مسیر یکسان برای همه کافی نیست", "وضعیت هر دانش‌آموز مستقل ثبت می‌شود تا مسیر بر اساس شواهد واقعی تغییر کند."],
      ["هوش مصنوعی باید قابل کنترل باشد", "مدل زبانی کمک می‌کند؛ اما منبع حقیقت آموزشی، قرارداد مهارت و شواهد یادگیری است."]
    ],
    howEyebrow: "چطور کار می‌کند",
    howTitle: "از برنامهٔ درسی تا تصمیم آموزشی، در چهار قدم.",
    howSteps: [
      ["۰۱", "نقشهٔ مهارت", "محتوای رسمی به مهارت‌ها، روابط و پیش‌نیازهای قابل محاسبه تبدیل می‌شود."],
      ["۰۲", "تشخیص", "سؤال‌های هدفمند مشخص می‌کنند دانش‌آموز دقیقاً در کدام مهارت مشکل دارد."],
      ["۰۳", "مدل دانش‌آموز", "تسلط، اعتماد، تلاش‌ها و بدفهمی‌های مشاهده‌شده برای هر دانش‌آموز نگه‌داری می‌شود."],
      ["۰۴", "قدم بعدی", "موتور تطبیقی از روی وضعیت فعلی، مناسب‌ترین اقدام یادگیری بعدی را پیشنهاد می‌دهد."]
    ],
    featuresEyebrow: "هستهٔ محصول",
    featuresTitle: "زیرساختی برای یادگیری شخصی‌سازی‌شده، نه یک چت‌بات عمومی.",
    features: [
      ["گراف برنامهٔ درسی", "ساختار برنامهٔ درسی و منبع آموزشی را قابل ردیابی می‌کند."],
      ["گراف مهارت", "مهارت‌ها و پیش‌نیازها را به یک گراف قابل محاسبه تبدیل می‌کند."],
      ["موتور تشخیص", "با سؤال تشخیصی محل ضعف و بدفهمی احتمالی را پیدا می‌کند."],
      ["مدل دانش‌آموز", "برای هر دانش‌آموز یک وضعیت یادگیری مستقل و به‌روزشونده نگه می‌دارد."],
      ["تمرین تطبیقی", "تمرین و مرور بعدی را از روی شواهد و پیش‌نیازها انتخاب می‌کند."],
      ["هوشمندی معلم", "به معلم دید روشن‌تری از مهارت‌ها، بدفهمی‌ها و مسیر بازبینی می‌دهد."]
    ],
    studentEyebrow: "برای دانش‌آموز",
    studentTitle: "بدان الان کجایی و بعد چه کاری باید انجام بدهی.",
    studentText:
      "تجربهٔ دانش‌آموز وضعیت تسلط، سؤال تشخیصی، سابقهٔ تلاش و قدم بعدی را در یک جریان فارسی و قابل فهم کنار هم قرار می‌دهد.",
    studentCta: "ورود به تجربه دانش‌آموز",
    teacherEyebrow: "برای معلم",
    teacherTitle: "شواهد را ببین؛ تصمیم آموزشی را توضیح‌پذیر نگه دار.",
    teacherText:
      "هوشمندی بازبینی معلم برای مشاهدهٔ مهارت‌ها، سؤال‌ها، وضعیت بازبینی و تصمیم‌های آموزشی طراحی شده است.",
    teacherCta: "مشاهده دموی معلم",
    trustEyebrow: "اعتماد آموزشی",
    trustTitle: "هوش مصنوعی کمک می‌کند؛ تصمیم آموزشی باید قابل ممیزی بماند.",
    trustText:
      "در فهمیو، مدل زبانی جای برنامهٔ درسی، شواهد مهارتی یا بازبینی انسانی را نمی‌گیرد. محتوای نمایشی و پذیرش واقعی از هم جدا نگه داشته می‌شوند.",
    trustPills: ["هم‌راستا با منبع", "آگاه از بازبینی انسانی", "قدم بعدی توضیح‌پذیر", "فارسی‌محور"],
    finalTitle: "یادگیری شخصی‌سازی‌شده باید از شناخت واقعی دانش‌آموز شروع شود.",
    finalText: "فهمیو را با تجربهٔ فعلی دانش‌آموز ببین یا معماری محصول را بررسی کن.",
    finalPrimary: "شروع تجربه",
    finalSecondary: "نمایش محصول",
    footerTagline: "سیستم یادگیری تطبیقی",
    footerLinks: [
      ["تجربه دانش‌آموز", "/learn"],
      ["تمرین تطبیقی", "/practice"],
      ["نمایش محصول", "/launch"],
      ["بازبینی معلم", "/teacher/review"]
    ]
  },
  en: {
    languageLabel: "Persian",
    themeLight: "Light mode",
    themeDark: "Dark mode",
    nav: [
      ["How Fahmio works", "/how-it-works"],
      ["Curriculum", "/curriculum"],
      ["Capabilities", "/capabilities"],
      ["For teachers", "/for-teachers"],
      ["Learning trust", "/learning-trust"],
      ["Knowledge base", "/knowledge"]
    ],
    eyebrow: "Fahmio · Adaptive Learning System",
    heroTitleA: "Every learner deserves",
    heroTitleB: "a path that adapts.",
    heroLead:
      "Fahmio models real learning state from skills, prerequisites, diagnostic responses and attempt history so the next learning step can be personalized, clear and explainable.",
    primaryCta: "Start learning experience",
    secondaryCta: "How Fahmio works",
    heroNote: "The current release starts with Grade 8 mathematics and is designed to expand across learning domains over time.",
    visualLabel: "Adaptive Learning System",
    visualTitle: "Diagnose → model → decide the next step",
    visualRows: [
      ["Diagnose", "Locate the actual skill gap or misconception"],
      ["Model", "Track mastery state for each learner"],
      ["Adapt", "Choose the next step from learning evidence"]
    ],
    stats: [
      ["98", "modeled skills"],
      ["98", "diagnostic questions"],
      ["7", "learning architecture layers"],
      ["2", "learner and teacher views"]
    ],
    problemEyebrow: "The problem",
    problemTitle: "Learning is more than a score.",
    problemLead:
      "Two learners with similar scores can have completely different prerequisite gaps, misconceptions and next-best actions.",
    problems: [
      ["A score does not explain why", "Fahmio connects responses to skills, prerequisites and likely misconceptions."],
      ["One path cannot fit everyone", "Each learner keeps an independent state so the path can change with real evidence."],
      ["AI needs educational boundaries", "Language models can assist, while skills, evidence and review remain the source of truth."]
    ],
    howEyebrow: "How it works",
    howTitle: "From curriculum to an educational decision in four steps.",
    howSteps: [
      ["01", "Skill map", "Official learning content becomes computable skills, relationships and prerequisites."],
      ["02", "Diagnosis", "Targeted questions identify where a learner is actually struggling."],
      ["03", "Learner model", "Mastery, confidence, attempts and observed misconceptions are tracked per learner."],
      ["04", "Next step", "The adaptive engine recommends the next learning action from the current state."]
    ],
    featuresEyebrow: "Product core",
    featuresTitle: "Infrastructure for personalized learning, not a generic chatbot.",
    features: [
      ["Curriculum Graph", "Makes curriculum structure and source alignment traceable."],
      ["Skill Graph", "Turns skills and prerequisites into a computable graph."],
      ["Diagnostic Engine", "Finds skill gaps and likely misconceptions with targeted questions."],
      ["Student Model", "Maintains an independent, evolving learning state for every learner."],
      ["Adaptive Practice", "Selects practice and review actions from evidence and prerequisites."],
      ["Teacher Intelligence", "Gives teachers a clearer view of skills, misconceptions and review decisions."]
    ],
    studentEyebrow: "For learners",
    studentTitle: "Know where you are and what to do next.",
    studentText:
      "The learner experience brings mastery state, diagnostic questions, attempt history and the next step into one understandable flow.",
    studentCta: "Open learner experience",
    teacherEyebrow: "For teachers",
    teacherTitle: "See the evidence and keep educational decisions explainable.",
    teacherText:
      "Teacher Review Intelligence is designed to inspect skills, questions, review status and educational decisions.",
    teacherCta: "Open teacher demo",
    trustEyebrow: "Learning trust",
    trustTitle: "AI can assist; educational decisions must remain auditable.",
    trustText:
      "In Fahmio, a language model does not replace curriculum, skill evidence or human review. Demo content and real acceptance stay explicitly separated.",
    trustPills: ["Source-aligned", "Human review aware", "Explainable next step", "Persian-first"],
    finalTitle: "Personalized learning should begin with a real understanding of the learner.",
    finalText: "Explore Fahmio through the current learner experience or inspect the product architecture.",
    finalPrimary: "Start experience",
    finalSecondary: "Product showcase",
    footerTagline: "Adaptive Learning System",
    footerLinks: [
      ["Learner experience", "/learn"],
      ["Adaptive practice", "/practice"],
      ["Product showcase", "/launch"],
      ["Teacher review", "/teacher/review"]
    ]
  }
} as const;

export default function Home() {
  const [language, setLanguage] = useState<Language>("fa");
  const [theme, setTheme] = useState<Theme>("light");

  useEffect(() => {
    const savedTheme = window.localStorage.getItem("fahmio-theme");
    if (savedTheme === "dark" || savedTheme === "light") {
      setTheme(savedTheme);
      return;
    }

    if (window.matchMedia("(prefers-color-scheme: dark)").matches) {
      setTheme("dark");
    }
  }, []);

  useEffect(() => {
    window.localStorage.setItem("fahmio-theme", theme);
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  const t = copy[language];
  const direction = language === "fa" ? "rtl" : "ltr";
  const themeLabel = theme === "dark" ? t.themeLight : t.themeDark;

  useEffect(() => {
    document.documentElement.lang = language;
    document.documentElement.dir = direction;
    document.title =
      language === "fa"
        ? "فهمیو — سیستم یادگیری تطبیقی"
        : "Fahmio — Adaptive Learning System";

    const description = document.querySelector<HTMLMetaElement>(
      'meta[name="description"]'
    );

    if (description) {
      description.content =
        language === "fa"
          ? "فهمیو یک سیستم یادگیری تطبیقی فارسی‌محور برای تشخیص مهارت، مدل‌سازی وضعیت یادگیری و پیشنهاد قدم بعدی هر دانش‌آموز است."
          : "Fahmio is an adaptive learning system for skill diagnosis, learner-state modeling, and explainable next-step recommendations.";
    }
  }, [direction, language]);

  const navItems = useMemo(() => t.nav, [t]);

  return (
    <main
      className={styles.page}
      data-theme={theme}
      data-language={language}
      dir={direction}
    >
      <div className={styles.ambient} aria-hidden="true">
        <span className={styles.ambientOne} />
        <span className={styles.ambientTwo} />
        <span className={styles.gridGlow} />
      </div>

      <header className={styles.header}>
        <a className={styles.brand} href="/" aria-label={language === "fa" ? "صفحه اصلی فهمیو" : "Fahmio home"}>
          <img
            className={styles.brandLogo}
            src="/brand/fahmio-mark.svg"
            alt={language === "fa" ? "نشان فهمیو" : "Fahmio mark"}
            width="42"
            height="42"
          />
          <span className={styles.brandText}>
            <strong>{language === "fa" ? "فهمیو" : "Fahmio"}</strong>
            <small>
              {language === "fa"
                ? "سیستم یادگیری تطبیقی"
                : "Adaptive Learning System"}
            </small>
          </span>
        </a>

        <nav className={styles.nav} aria-label={language === "fa" ? "ناوبری اصلی" : "Primary navigation"}>
          {navItems.map(([label, href]) => (
            <a href={href} key={href}>
              {label}
            </a>
          ))}
        </nav>

        <div className={styles.controls}>
          <a className={styles.roleQuickLink} href="/for-students">
            {language === "fa" ? "دانش‌آموز" : "Student"}
          </a>
          <a className={styles.roleQuickLink} href="/for-teachers">
            {language === "fa" ? "معلم" : "Teacher"}
          </a>

          <button
            className={styles.preferenceButton}
            type="button"
            onClick={() => setLanguage(language === "fa" ? "en" : "fa")}
            aria-label={
              language === "fa"
                ? "تغییر زبان به انگلیسی"
                : "Switch language to Persian"
            }
          >
            <span className={styles.preferenceIcon} aria-hidden="true">◎</span>
            <span>{language === "fa" ? "انگلیسی" : "Persian"}</span>
          </button>

          <button
            className={styles.preferenceButton}
            type="button"
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
            aria-label={themeLabel}
            title={themeLabel}
          >
            <span className={styles.preferenceIcon} aria-hidden="true">
              {theme === "dark" ? "☀" : "◐"}
            </span>
            <span>
              {theme === "dark"
                ? language === "fa"
                  ? "روشن"
                  : "Light"
                : language === "fa"
                  ? "تاریک"
                  : "Dark"}
            </span>
          </button>
        </div>
      </header>

      <nav
        className={styles.mobileNav}
        aria-label={language === "fa" ? "ناوبری موبایل" : "Mobile navigation"}
      >
        <a className={styles.mobileRoleLink} href="/for-students">
          {language === "fa" ? "برای دانش‌آموز" : "For students"}
        </a>
        <a className={styles.mobileRoleLink} href="/for-teachers">
          {language === "fa" ? "برای معلم" : "For teachers"}
        </a>
        {navItems
          .filter(([, href]) => href !== "/for-teachers")
          .map(([label, href]) => (
            <a href={href} key={`mobile-${href}`}>
              {label}
            </a>
          ))}
      </nav>
      <section className={styles.hero}>
        <div className={styles.heroCopy}>
          <div className={styles.eyebrow}>
            <span className={styles.liveDot} />
            {t.eyebrow}
          </div>

          <h1>
            <span>{t.heroTitleA}</span>
            <strong>{t.heroTitleB}</strong>
          </h1>

          <p className={styles.heroLead}>{t.heroLead}</p>

          <div className={styles.heroActions}>
            <a className={styles.primaryButton} href="/learn">
              {t.primaryCta}
              <span aria-hidden="true">↗</span>
            </a>
            <a className={styles.secondaryButton} href="/how-it-works">
              {t.secondaryCta}
            </a>
          </div>

          <p className={styles.heroNote}>{t.heroNote}</p>
        </div>

        <div className={styles.heroVisual}>
          <div className={styles.orbit} aria-hidden="true">
            <span className={styles.orbitDotOne} />
            <span className={styles.orbitDotTwo} />
            <span className={styles.orbitDotThree} />
          </div>


          <div className={styles.signalCard}>
            <span>{t.visualLabel}</span>
            <strong>{t.visualTitle}</strong>
            <div className={styles.signalRows}>
              {t.visualRows.map(([label, description], index) => (
                <div key={label}>
                  <span className={styles.signalNumber}>
                    {language === "fa" ? ["۱", "۲", "۳"][index] : index + 1}
                  </span>
                  <p>
                    <strong>{label}</strong>
                    <small>{description}</small>
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className={styles.stats} aria-label={language === "fa" ? "وضعیت محصول" : "Product facts"}>
        {t.stats.map(([value, label]) => (
          <article key={label}>
            <strong>{value}</strong>
            <span>{label}</span>
          </article>
        ))}
      </section>

      <section className={styles.section} id="problem">
        <div className={styles.sectionHeading}>
          <span>{t.problemEyebrow}</span>
          <h2>{t.problemTitle}</h2>
          <p>{t.problemLead}</p>
        </div>
        <div className={styles.problemGrid}>
          {t.problems.map(([title, description], index) => (
            <article className={styles.problemCard} key={title}>
              <span className={styles.cardIndex}>{localizedCardIndex(index, language)}</span>
              <h3>{title}</h3>
              <p>{description}</p>
            </article>
          ))}
        </div>
      </section>

      <section className={`${styles.section} ${styles.howSection}`} id="how">
        <div className={styles.sectionHeading}>
          <span>{t.howEyebrow}</span>
          <h2>{t.howTitle}</h2>
        </div>
        <div className={styles.howGrid}>
          {t.howSteps.map(([number, title, description]) => (
            <article className={styles.howCard} key={number}>
              <span>{number}</span>
              <h3>{title}</h3>
              <p>{description}</p>
            </article>
          ))}
        </div>
      </section>

      <section className={styles.section} id="features">
        <div className={styles.sectionHeading}>
          <span>{t.featuresEyebrow}</span>
          <h2>{t.featuresTitle}</h2>
        </div>
        <div className={styles.featureGrid}>
          {t.features.map(([title, description], index) => (
            <article className={styles.featureCard} key={title}>
              <span className={styles.featureIcon} aria-hidden="true">
                {["⌁", "◇", "◎", "◉", "↗", "◫"][index]}
              </span>
              <h3>{title}</h3>
              <p>{description}</p>
            </article>
          ))}
        </div>
      </section>

      <section className={styles.audienceSection}>
        <article className={styles.audienceCard}>
          <span>{t.studentEyebrow}</span>
          <h2>{t.studentTitle}</h2>
          <p>{t.studentText}</p>
          <a href="/learn">
            {t.studentCta}
            <span aria-hidden="true">↗</span>
          </a>
        </article>

        <article className={`${styles.audienceCard} ${styles.teacherCard}`} id="teacher">
          <span>{t.teacherEyebrow}</span>
          <h2>{t.teacherTitle}</h2>
          <p>{t.teacherText}</p>
          <a href="/teacher/review">
            {t.teacherCta}
            <span aria-hidden="true">↗</span>
          </a>
        </article>
      </section>

      <section className={styles.trustSection} id="trust">
        <div>
          <span className={styles.trustEyebrow}>{t.trustEyebrow}</span>
          <h2>{t.trustTitle}</h2>
          <p>{t.trustText}</p>
        </div>
        <div className={styles.trustPills}>
          {t.trustPills.map((pill) => (
            <span key={pill}>{pill}</span>
          ))}
        </div>
      </section>

      <section className={styles.audienceSection} aria-label={language === "fa" ? "راهنماهای یادگیری" : "Learning guides"}>
        <article className={styles.audienceCard}>
          <span>{language === "fa" ? "راهنمای یادگیری تطبیقی" : "Adaptive learning guide"}</span>
          <h2>{language === "fa" ? "سیستم یادگیری تطبیقی چیست و چطور کار می‌کند؟" : "What is an adaptive learning system and how does it work?"}</h2>
          <p>{language === "fa" ? "تعریف، معماری، ارزیابی تشخیصی، مدل دانش‌آموز و نقش معلم را در راهنمای جامع فهمیو بخوانید." : "Explore the definition, architecture, diagnostics, learner model and teacher role in Fahmio’s complete guide."}</p>
          <a href="/knowledge/adaptive-learning-system">{language === "fa" ? "خواندن راهنمای جامع" : "Read the complete guide"}<span aria-hidden="true">↗</span></a>
        </article>
        <article className={`${styles.audienceCard} ${styles.teacherCard}`}>
          <span>{language === "fa" ? "هوش مصنوعی آموزشی" : "Educational AI"}</span>
          <h2>{language === "fa" ? "هوش مصنوعی در آموزش باید قابل توضیح و تحت نظارت انسان باشد." : "Educational AI should remain explainable and human-supervised."}</h2>
          <p>{language === "fa" ? "اصول اعتماد آموزشی، مرز مدل زبانی، شواهد مهارتی و نظارت انسانی در فهمیو را ببینید." : "Review Fahmio’s principles for learning trust, language-model boundaries, skill evidence and human oversight."}</p>
          <a href="/learning-trust">{language === "fa" ? "اصول اعتماد آموزشی" : "Learning trust principles"}<span aria-hidden="true">↗</span></a>
        </article>
      </section>

      <section className={styles.finalCta}>
        <div>
          <span>{language === "fa" ? "فهمیو" : "Fahmio"}</span>
          <h2>{t.finalTitle}</h2>
          <p>{t.finalText}</p>
        </div>
        <div className={styles.finalActions}>
          <a className={styles.primaryButton} href="/learn">
            {t.finalPrimary}
            <span aria-hidden="true">↗</span>
          </a>
          <a className={styles.secondaryButton} href="/how-it-works">
            {t.finalSecondary}
          </a>
        </div>
      </section>

      <footer className={styles.footer}>
        <div className={styles.footerBrandBlock}>
          <div className={styles.footerBrandTitle}>
            <img
              src="/brand/fahmio-mark.svg"
              alt=""
              width="44"
              height="44"
            />
            <div>
              <strong>{language === "fa" ? "فهمیو" : "Fahmio"}</strong>
              <span>{t.footerTagline}</span>
            </div>
          </div>
          <p>
            {language === "fa"
              ? "یادگیری تطبیقی مبتنی بر برنامهٔ درسی، شواهد مهارتی و نظارت انسانی."
              : "Adaptive learning grounded in curriculum, skill evidence and human oversight."}
          </p>
        </div>

        <div className={styles.footerColumns}>
          <div className={styles.footerColumn}>
            <strong>{language === "fa" ? "محصول" : "Product"}</strong>
            <a href="/student">
              {language === "fa" ? "مسیر دانش‌آموز" : "Student path"}
            </a>
            <a href="/teacher">
              {language === "fa" ? "مسیر معلم" : "Teacher path"}
            </a>
            <a href="/curriculum">
              {language === "fa" ? "پایه‌ها و دروس" : "Grades & curriculum"}
            </a>
          </div>

          <div className={styles.footerColumn}>
            <strong>
              {language === "fa" ? "شناخت فهمیو" : "Discover Fahmio"}
            </strong>
            <a href="/how-it-works">
              {language === "fa"
                ? "فهمیو چطور کار می‌کند"
                : "How Fahmio works"}
            </a>
            <a href="/how-it-works/student">
              {language === "fa" ? "برای دانش‌آموز" : "For students"}
            </a>
            <a href="/how-it-works/teacher">
              {language === "fa" ? "برای معلم" : "For teachers"}
            </a>
            <a href="/knowledge">
              {language === "fa" ? "پایگاه دانش" : "Knowledge base"}
            </a>
          </div>

          <div className={styles.footerColumn}>
            <strong>{language === "fa" ? "تجربهٔ فعلی" : "Current experience"}</strong>
            <a href="/learn">{language === "fa" ? "یادگیری" : "Learning"}</a>
            <a href="/practice">
              {language === "fa" ? "تمرین تطبیقی" : "Adaptive practice"}
            </a>
            <a href="/tutor">
              {language === "fa" ? "راهنمای سقراطی" : "Socratic tutor"}
            </a>
          </div>
        </div>

        <div className={styles.footerLegal}>
          <span>{language === "fa" ? "© ۲۰۲۶ فهمیو" : "© 2026 Fahmio"}</span>
          <span>
            {language === "fa"
              ? "تصمیم‌های آموزشی پرریسک باید تحت نظارت انسان باقی بمانند."
              : "High-stakes educational decisions remain human-led."}
          </span>
        </div>
      </footer>
    </main>
  );
}
