"use client";

import styles from "../role-experience.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

const journey = [
  {
    step: "۱",
    titleFa: "یاد بگیر",
    titleEn: "Learn",
    textFa: "درس بعدی را کوتاه و روشن شروع کن و روی یک مهارت مشخص تمرکز داشته باش.",
    textEn: "Start the next lesson with a clear focus on one specific skill.",
    href: "/learn",
  },
  {
    step: "۲",
    titleFa: "خودت را بسنج",
    titleEn: "Diagnose",
    textFa: "با چند سؤال کوتاه مشخص کن کدام بخش را بلدی و کجا نیاز به تمرین داری.",
    textEn: "Use a short diagnostic to identify strengths and gaps.",
    href: "/learn",
  },
  {
    step: "۳",
    titleFa: "تمرین کن",
    titleEn: "Practice",
    textFa: "تمرین‌های بعدی بر اساس وضعیت یادگیری تو انتخاب می‌شوند.",
    textEn: "Your next practice items adapt to your current learning state.",
    href: "/practice",
  },
  {
    step: "۴",
    titleFa: "راهنمایی بگیر",
    titleEn: "Get guidance",
    textFa: "اگر گیر کردی، راهنما با سؤال و سرنخ کمکت می‌کند خودت به پاسخ برسی.",
    textEn: "When stuck, guided hints help you reason toward the answer.",
    href: "/tutor",
  },
];

export default function StudentPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.studentHero}>
          <div className={styles.heroCopy}>
            <span className={styles.kicker}>
              {fa ? "خانهٔ یادگیری من" : "My learning home"}
            </span>

            <h1>
              {fa
                ? "امروز فقط روی قدم بعدی تمرکز کن."
                : "Focus on your next learning step today."}
            </h1>

            <p>
              {fa
                ? "فهمیو مسیر یادگیری را ساده می‌کند: یاد بگیر، خودت را بسنج، تمرین کن و هر وقت لازم بود راهنمایی بگیر."
                : "Fahmio keeps learning simple: learn, diagnose, practice, and get guidance when needed."}
            </p>

            <div className={styles.heroActions}>
              <a className={styles.primaryButton} href="/learn">
                {fa ? "ادامهٔ یادگیری" : "Continue learning"}
                <span aria-hidden="true">{fa ? "←" : "→"}</span>
              </a>

              <a className={styles.ghostButton} href="/curriculum">
                {fa ? "برنامهٔ درسی من" : "My curriculum"}
              </a>
            </div>
          </div>

          <aside className={styles.focusCard}>
            <div className={styles.focusHeader}>
              <span>{fa ? "پیشنهاد امروز" : "Today’s focus"}</span>
              <strong>{fa ? "مسیر یادگیری آماده" : "Ready learning path"}</strong>
            </div>

            <div className={styles.lessonPreview}>
              <div>
                <span className={styles.mutedLabel}>
                  {fa ? "قدم بعدی" : "Next step"}
                </span>
                <strong>
                  {fa ? "یادگیری را از مسیر آماده ادامه بده" : "Continue from an available learning path"}
                </strong>
              </div>

              <span className={styles.readyBadge}>
                {fa ? "آماده" : "Ready"}
              </span>
            </div>

            <div className={styles.progressBlock}>
              <div className={styles.progressMeta}>
                <span>{fa ? "پیشرفت مسیر" : "Path progress"}</span>
                <strong>{fa ? "پس از شروع مسیر ثبت می‌شود" : "Recorded after you begin"}</strong>
              </div>

              <div className={styles.progressTrack}>
                <span style={{ width: "0%" }} />
              </div>
            </div>

            <a className={styles.cardAction} href="/learn">
              {fa ? "از همین‌جا ادامه بده" : "Continue from here"}
            </a>
          </aside>
        </section>

        <section className={styles.quickStats} aria-label={fa ? "وضعیت یادگیری" : "Learning status"}>
          <article>
            <span>{fa ? "مهارت در حال یادگیری" : "Current skill"}</span>
            <strong>{fa ? "پس از شروع" : "After you begin"}</strong>
            <small>{fa ? "تمرکز روی یک هدف مشخص" : "One clear focus"}</small>
          </article>

          <article>
            <span>{fa ? "قدم بعدی" : "Next action"}</span>
            <strong>{fa ? "پس از تشخیص مشخص می‌شود" : "Resolved after diagnosis"}</strong>
            <small>{fa ? "بعد از تشخیص کوتاه" : "After a short diagnostic"}</small>
          </article>

          <article>
            <span>{fa ? "راهنما" : "Guidance"}</span>
            <strong>{fa ? "در دسترس" : "Available"}</strong>
            <small>{fa ? "هر وقت نیاز داشتی" : "Whenever you need it"}</small>
          </article>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionIntro}>
            <span className={styles.kicker}>
              {fa ? "مسیر یادگیری" : "Learning journey"}
            </span>

            <h2>
              {fa
                ? "چهار قدم؛ یک مسیر پیوسته"
                : "Four steps, one continuous journey"}
            </h2>

            <p>
              {fa
                ? "لازم نیست بین بخش‌های مختلف سردرگم شوی. هر مرحله تو را برای مرحلهٔ بعد آماده می‌کند."
                : "There is no need to figure out where to go next. Each step naturally leads to the next one."}
            </p>
          </div>

          <div className={styles.journeyGrid}>
            {journey.map((item) => (
              <a className={styles.journeyCard} href={item.href} key={item.step}>
                <span className={styles.stepBubble}>{item.step}</span>
                <h3>{fa ? item.titleFa : item.titleEn}</h3>
                <p>{fa ? item.textFa : item.textEn}</p>
                <span className={styles.inlineLink}>
                  {fa ? "باز کردن" : "Open"}
                  <span aria-hidden="true">{fa ? "←" : "→"}</span>
                </span>
              </a>
            ))}
          </div>
        </section>

        <section className={styles.splitSection}>
          <article className={styles.masteryCard}>
            <div className={styles.sectionIntro}>
              <span className={styles.kicker}>
                {fa ? "تسلط من" : "My mastery"}
              </span>
              <h2>
                {fa ? "پیشرفت را ساده ببین" : "See progress clearly"}
              </h2>
            </div>

            <div className={styles.masteryList}>
              <div>
                <span>{fa ? "مهارت‌های آمادهٔ تمرین" : "Skills ready to practice"}</span>
                <strong>{fa ? "بعد از تشخیص مشخص می‌شود" : "Resolved after diagnosis"}</strong>
              </div>

              <div>
                <span>{fa ? "تمرین پیشنهادی" : "Recommended practice"}</span>
                <strong>{fa ? "متناسب با وضعیت یادگیری" : "Adaptive to your state"}</strong>
              </div>

              <div>
                <span>{fa ? "کمک آموزشی" : "Learning support"}</span>
                <strong>{fa ? "راهنمای مرحله‌ای" : "Step-by-step guidance"}</strong>
              </div>
            </div>
          </article>

          <article className={styles.safetyCard}>
            <span className={styles.kicker}>
              {fa ? "محتوای قابل اعتماد" : "Trusted curriculum"}
            </span>

            <h2>
              {fa
                ? "فقط مسیرهای آماده وارد تجربهٔ یادگیری می‌شوند."
                : "Only ready curriculum enters the learning experience."}
            </h2>

            <p>
              {fa
                ? "بخش‌هایی از پایه اول در حال آماده‌سازی و بازبینی هستند. تا تکمیل تأیید انسانی، ورود مستقیم آن‌ها به یادگیری و تمرین بسته می‌ماند."
                : "Parts of Grade 1 remain under preparation and review. Direct learner activation stays blocked until qualified human review is complete."}
            </p>

            <a className={styles.ghostButton} href="/grade1">
              {fa ? "مشاهدهٔ وضعیت پایه اول" : "View Grade 1 status"}
            </a>
          </article>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}