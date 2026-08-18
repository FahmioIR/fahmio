"use client";

import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

export default function LoginPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "ورود به فهمیو" : "Enter Fahmio"}
            </span>
            <h1>
              {fa
                ? "مسیرت را بر اساس نقش واقعی خودت شروع کن."
                : "Start with the role that matches your real learning context."}
            </h1>
            <p>
              {fa
                ? "فهمیو تجربهٔ دانش‌آموز و معلم را جدا نگه می‌دارد تا هر نقش اطلاعات، ابزارها و تصمیم‌های متناسب خودش را ببیند."
                : "Fahmio separates learner and teacher experiences so each role sees the right information, tools and decisions."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>
              {fa ? "وضعیت احراز هویت" : "Authentication status"}
            </strong>
            <p>
              {fa
                ? "در این Preview عمداً ورود جعلی نمی‌سازیم. مسیرهای نقش‌محور آماده می‌شوند و اتصال امن حساب کاربری در فاز Auth انجام خواهد شد."
                : "This Preview intentionally avoids fake authentication. Role-aware flows are being established first; secure account identity is the dedicated Auth phase."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.roleGrid}>
            <article className={styles.roleCard}>
              <div className={styles.roleIcon}>{fa ? "د" : "S"}</div>
              <h2>{fa ? "دانش‌آموز" : "Student"}</h2>
              <p>
                {fa
                  ? "پایه و درس را انتخاب کن، وضعیت یادگیری‌ات را ببین و قدم بعدی را با شواهد واقعی پیدا کن."
                  : "Choose grade and subject, inspect your learning state, and find the next evidence-based step."}
              </p>
              <div className={styles.actionRow}>
                <a className={styles.primaryAction} href="/student">
                  {fa ? "ادامه به مسیر دانش‌آموز" : "Continue as student"}
                </a>
                <a className={styles.secondaryAction} href="/learn">
                  {fa ? "باز کردن تجربهٔ فعلی" : "Open current learner experience"}
                </a>
              </div>
            </article>

            <article className={styles.roleCard}>
              <div className={styles.roleIcon}>{fa ? "م" : "T"}</div>
              <h2>{fa ? "معلم" : "Teacher"}</h2>
              <p>
                {fa
                  ? "پایه‌ها و درس‌های تدریس را مشخص کن و شواهد مهارتی، نیازهای مرور و تصمیم‌های قابل توضیح را دنبال کن."
                  : "Define teaching grades and subjects, then work with mastery evidence, review needs and explainable decisions."}
              </p>
              <div className={styles.actionRow}>
                <a className={styles.primaryAction} href="/teacher">
                  {fa ? "ادامه به مسیر معلم" : "Continue as teacher"}
                </a>
                <a className={styles.secondaryAction} href="/teacher/review">
                  {fa ? "باز کردن دموی مرور معلم" : "Open teacher review demo"}
                </a>
              </div>
            </article>
          </div>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
