"use client";

import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

const learnerJourney = [
  ["۱", "پایه و درس", "Grade and subject"],
  ["۲", "تشخیص", "Diagnosis"],
  ["۳", "مدل مهارت", "Skill state"],
  ["۴", "تمرین مناسب", "Right practice"],
  ["۵", "راهنمایی", "Guidance"],
  ["۶", "بازخورد و پیشروی", "Feedback and progress"],
] as const;

export default function ForStudentsPage() {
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
                ? "قرار نیست همه یک مسیر را طی کنند؛ قرار است هر دانش‌آموز بفهمد قدم بعدی خودش چیست."
                : "Not every learner needs the same path; each learner needs a clear next step."}
            </h1>
            <p>
              {fa
                ? "فهمیو تلاش می‌کند به‌جای تکرار بی‌هدف یا پرش سریع به پاسخ، وضعیت مهارتی را روشن کند و تمرین و راهنمایی را به همان وضعیت وصل کند."
                : "Fahmio aims to replace aimless repetition and instant answer dumping with a clearer skill state, targeted practice and appropriate guidance."}
            </p>
            <div className={styles.actionRow}>
              <a className={styles.primaryAction} href="/student">
                {fa ? "انتخاب پایه" : "Choose grade"}
              </a>
              <a className={styles.secondaryAction} href="/how-it-works/student">
                {fa ? "دیدن مسیر کامل" : "See the full journey"}
              </a>
            </div>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "سؤال اصلی فهمیو" : "Fahmio's core question"}</strong>
            <p>
              {fa
                ? "دانش‌آموز الان دقیقاً در کدام مهارت است، چه شواهدی داریم و قدم بعدیِ مفید چیست؟"
                : "Where exactly is the learner now, what evidence do we have, and what next action is useful?"}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionHeader}>
            <h2>{fa ? "تجربهٔ دانش‌آموز از ابتدا تا پیشروی" : "The learner journey"}</h2>
          </div>

          <div className={styles.journeyGrid}>
            {learnerJourney.map(([number, faTitle, enTitle], index) => (
              <article className={styles.journeyCard} key={enTitle}>
                <span>{fa ? number : index + 1}</span>
                <strong>{fa ? faTitle : enTitle}</strong>
              </article>
            ))}
          </div>
        </section>

        <section className={styles.section}>
          <div className={styles.twoColumnPanel}>
            <article className={styles.deepPanel}>
              <h2>{fa ? "چه چیزی برای دانش‌آموز قابل مشاهده است؟" : "What can the learner see?"}</h2>
              <ul className={styles.detailList}>
                <li>{fa ? "مهارت یا هدفی که در حال یادگیری است." : "The current learning skill or objective."}</li>
                <li>{fa ? "نتیجهٔ تشخیص و نیاز احتمالی به مرور." : "Diagnostic results and likely review needs."}</li>
                <li>{fa ? "تمرین بعدی و دلیل انتخاب آن." : "The next practice action and why it was selected."}</li>
                <li>{fa ? "راهنمایی مرحله‌ای به‌جای لو دادن جواب." : "Scaffolded guidance instead of answer dumping."}</li>
              </ul>
            </article>

            <article className={styles.deepPanel}>
              <h2>{fa ? "چه چیزی هنوز در حال توسعه است؟" : "What is still being built?"}</h2>
              <ul className={styles.detailList}>
                <li>{fa ? "حساب کاربری واقعی و ورود هیبرید." : "Real accounts and hybrid authentication."}</li>
                <li>{fa ? "محتوای کامل همهٔ کتاب‌های پایهٔ ۱ تا ۱۲." : "Complete official curriculum for grades 1–12."}</li>
                <li>{fa ? "داشبورد پیشرفت چنددرس و چندپایه." : "Multi-subject and multi-grade progress dashboard."}</li>
              </ul>
            </article>
          </div>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
