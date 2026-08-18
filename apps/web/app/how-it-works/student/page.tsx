"use client";

import styles from "../../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../../product-foundation-ui";

const steps = [
  [
    "پایه و درس",
    "Grade & subject",
    "دانش‌آموز زمینهٔ واقعی یادگیری را مشخص می‌کند تا مسیر از همان ابتدا به برنامهٔ درسی درست متصل باشد.",
    "The learner sets grade and subject so the experience starts inside the correct curriculum context.",
  ],
  [
    "تشخیص نقطهٔ شروع",
    "Find the starting point",
    "پرسش‌های تشخیصی برای پیدا کردن شکاف مهارتی، پیش‌نیاز فراموش‌شده یا بدفهمی استفاده می‌شوند.",
    "Diagnostic questions identify skill gaps, missing prerequisites and likely misconceptions.",
  ],
  [
    "مدل مهارت",
    "Skill state",
    "فهمیو فقط نمره نگه نمی‌دارد؛ شواهد هر مهارت، تلاش‌ها و وضعیت تسلط به‌صورت مستقل دنبال می‌شوند.",
    "Fahmio tracks evidence, attempts and mastery per skill instead of relying on one score.",
  ],
  [
    "قدم بعدی",
    "Next step",
    "تمرین یا مرور بعدی از وضعیت واقعی دانش‌آموز و روابط پیش‌نیازی انتخاب می‌شود.",
    "The next practice or review action follows the learner state and prerequisite graph.",
  ],
  [
    "راهنمایی بدون لو دادن پاسخ",
    "Guidance without answer dumping",
    "راهنمای سقراطی با سؤال و نشانه کمک می‌کند دانش‌آموز خودش مسیر حل را بسازد.",
    "Socratic guidance uses questions and hints so the learner constructs the solution.",
  ],
  [
    "بازخورد قابل توضیح",
    "Explainable feedback",
    "دانش‌آموز می‌تواند ببیند چرا یک مهارت نیاز به تمرین دارد و چه شواهدی مسیر را تغییر داده‌اند.",
    "The learner can see why a skill needs attention and which evidence changed the path.",
  ],
] as const;

export default function StudentHowItWorksPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "فهمیو برای دانش‌آموز" : "Fahmio for students"}
            </span>
            <h1>
              {fa
                ? "یک مسیر شخصی که از فهم واقعی شروع می‌شود، نه از حدس."
                : "A personal path that starts from real understanding, not guesswork."}
            </h1>
            <p>
              {fa
                ? "فهمیو تلاش می‌کند دقیقاً مشخص کند دانش‌آموز چه چیزی را می‌داند، کجا گیر کرده و قدم بعدی منطقی چیست."
                : "Fahmio works to determine what the learner knows, where they are blocked and what the next sensible step should be."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "هدف تجربهٔ دانش‌آموز" : "Student experience goal"}</strong>
            <p>
              {fa
                ? "کمتر حدس زدن، کمتر تکرار بی‌هدف و تمرکز بیشتر روی مهارتی که واقعاً نیاز به توجه دارد."
                : "Less guesswork, less aimless repetition and more focus on the skill that actually needs attention."}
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
            <a className={styles.primaryAction} href="/student">
              {fa ? "انتخاب پایه" : "Choose grade"}
            </a>
            <a className={styles.secondaryAction} href="/practice">
              {fa ? "دیدن تمرین تطبیقی" : "See adaptive practice"}
            </a>
          </div>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
