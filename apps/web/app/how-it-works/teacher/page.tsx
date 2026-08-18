"use client";

import styles from "../../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../../product-foundation-ui";

const steps = [
  [
    "زمینهٔ کلاس",
    "Teaching context",
    "پایه‌ها، درس‌ها و در ادامه کلاس‌های معلم مشخص می‌شوند تا شواهد دانش‌آموز بدون زمینه تفسیر نشود.",
    "Grades, subjects and later classrooms establish context before learner evidence is interpreted.",
  ],
  [
    "دید مهارتی",
    "Skill-level view",
    "به‌جای یک نمرهٔ کلی، معلم می‌تواند وضعیت مهارت‌ها، پیش‌نیازها و شکاف‌های اصلی را ببیند.",
    "Instead of one aggregate score, teachers can inspect skills, prerequisites and key gaps.",
  ],
  [
    "شواهد و سابقه",
    "Evidence & history",
    "تلاش‌ها و شواهد برای توضیح اینکه چرا وضعیت یک مهارت تغییر کرده قابل بررسی می‌مانند.",
    "Attempts and evidence remain inspectable so mastery changes can be explained.",
  ],
  [
    "اولویت مرور",
    "Review priorities",
    "فهمیو می‌تواند دانش‌آموزها یا مهارت‌هایی را که به بازبینی انسانی نیاز دارند برجسته کند.",
    "Fahmio can surface learners or skills that deserve human review.",
  ],
  [
    "کنترل انسانی",
    "Human control",
    "سیستم پیشنهاد می‌دهد؛ تصمیم‌های آموزشی مهم و پرریسک باید زیر نظر معلم باقی بمانند.",
    "The system can recommend, while important and high-stakes decisions stay teacher-led.",
  ],
  [
    "مسیر قابل ممیزی",
    "Auditable path",
    "منبع محتوا، مهارت، شواهد و دلیل پیشنهاد بعدی باید قابل ردیابی باشند.",
    "Content source, skill evidence and the reason behind a recommendation should remain traceable.",
  ],
] as const;

export default function TeacherHowItWorksPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "فهمیو برای معلم" : "Fahmio for teachers"}
            </span>
            <h1>
              {fa
                ? "از «چه کسی نمرهٔ کمتری گرفت؟» به «کدام مهارت نیاز به مداخله دارد؟»"
                : "Move from “who scored lower?” to “which skill needs intervention?”"}
            </h1>
            <p>
              {fa
                ? "لایهٔ معلم برای دیدن شواهد، اولویت‌بندی بازبینی و حفظ کنترل انسانی روی تصمیم آموزشی طراحی می‌شود."
                : "The teacher layer is designed for evidence inspection, review prioritization and keeping humans in control of educational decisions."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "اصل مهم" : "Core principle"}</strong>
            <p>
              {fa
                ? "فهمیو قرار نیست جای معلم تصمیم بگیرد؛ قرار است دادهٔ پراکنده را به شواهد قابل بررسی تبدیل کند."
                : "Fahmio is not intended to replace teacher judgment; it turns scattered signals into inspectable evidence."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.stepsGrid}>
            {steps.map(([faTitle, enTitle, faText, enText], index) => (
              <article className={styles.stepCard} key={enTitle}>
                <span className={styles.stepNumber}>
                  {fa ? "۱۲۳۴۵۶"[index] : index + 1}
                </span>
                <h3>{fa ? faTitle : enTitle}</h3>
                <p>{fa ? faText : enText}</p>
              </article>
            ))}
          </div>

          <div className={styles.actionRow}>
            <a className={styles.primaryAction} href="/teacher">
              {fa ? "دیدن مسیر معلم" : "See teacher path"}
            </a>
            <a className={styles.secondaryAction} href="/teacher/review">
              {fa ? "باز کردن Teacher Review" : "Open Teacher Review"}
            </a>
          </div>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
