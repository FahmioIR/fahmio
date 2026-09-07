"use client";

import styles from "../role-experience.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

const attentionItems = [
  {
    titleFa: "مرور شواهد یادگیری",
    titleEn: "Review learning evidence",
    textFa: "وضعیت مهارت‌ها و پاسخ‌های اخیر را بررسی کن تا تصمیم آموزشی بعدی روشن باشد.",
    textEn: "Review recent skill states and responses to clarify the next instructional action.",
    href: "/teacher/review",
  },
  {
    titleFa: "وضعیت محتوای پایه اول",
    titleEn: "Grade 1 curriculum status",
    textFa: "محتوای مهندسی‌شده را پیش از فعال‌سازی دانش‌آموزی بررسی کن.",
    textEn: "Review engineered curriculum before learner activation.",
    href: "/teacher/review/grade1",
  },
  {
    titleFa: "ساختار برنامهٔ درسی",
    titleEn: "Curriculum structure",
    textFa: "پایه‌ها، درس‌ها و مسیرهای فعال را در یک نمای واحد ببین.",
    textEn: "See grades, subjects and active learning paths in one place.",
    href: "/curriculum",
  },
];

export default function TeacherPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.teacherHero}>
          <div className={styles.heroCopy}>
            <span className={styles.kicker}>
              {fa ? "مرکز کار معلم" : "Teacher workspace"}
            </span>

            <h1>
              {fa
                ? "سریع بفهم چه چیزی نیاز به توجه دارد."
                : "Know what needs your attention, quickly."}
            </h1>

            <p>
              {fa
                ? "فهمیو شواهد یادگیری، وضعیت برنامهٔ درسی و کارهای مهم را کنار هم می‌گذارد تا زمان معلم صرف تصمیم آموزشی شود، نه پیدا کردن اطلاعات."
                : "Fahmio brings learning evidence, curriculum status and priority actions together so teachers can focus on instruction."}
            </p>

            <div className={styles.heroActions}>
              <a className={styles.primaryButton} href="/teacher/review">
                {fa ? "مشاهدهٔ موارد نیازمند توجه" : "Review priority items"}
                <span aria-hidden="true">←</span>
              </a>

              <a className={styles.ghostButton} href="/curriculum">
                {fa ? "برنامهٔ درسی" : "Curriculum"}
              </a>
            </div>
          </div>

          <aside className={styles.teacherSummary}>
            <span className={styles.kicker}>
              {fa ? "نمای امروز" : "Today"}
            </span>

            <div className={styles.teacherMetric}>
              <strong>{fa ? "بازبینی محتوا" : "Content review"}</strong>
              <span>{fa ? "پایه اول در انتظار تأیید انسانی" : "Grade 1 awaits human review"}</span>
            </div>

            <div className={styles.teacherMetric}>
              <strong>{fa ? "مسیر فعال" : "Active path"}</strong>
              <span>{fa ? "ریاضی پایه هشتم" : "Grade 8 Mathematics"}</span>
            </div>

            <div className={styles.teacherMetric}>
              <strong>{fa ? "اقدام پیشنهادی" : "Recommended action"}</strong>
              <span>{fa ? "مرور شواهد و وضعیت برنامهٔ درسی" : "Review evidence and curriculum status"}</span>
            </div>
          </aside>
        </section>

        <section className={styles.teacherOverview}>
          <article className={styles.overviewCard}>
            <span>{fa ? "کلاس‌ها" : "Classes"}</span>
            <strong>{fa ? "آمادهٔ اتصال" : "Ready to connect"}</strong>
            <p>
              {fa
                ? "ساختار محصول برای اتصال کلاس و دانش‌آموز آماده شده است."
                : "The product structure is prepared for classroom and learner connections."}
            </p>
          </article>

          <article className={styles.overviewCard}>
            <span>{fa ? "دانش‌آموزان" : "Students"}</span>
            <strong>{fa ? "شواهد‌محور" : "Evidence-led"}</strong>
            <p>
              {fa
                ? "تصمیم بعدی باید از وضعیت مهارت و پاسخ‌های واقعی دانش‌آموز بیاید."
                : "Next actions should come from actual skill state and learner responses."}
            </p>
          </article>

          <article className={styles.overviewCard}>
            <span>{fa ? "برنامهٔ درسی" : "Curriculum"}</span>
            <strong>{fa ? "شفاف" : "Transparent"}</strong>
            <p>
              {fa
                ? "محتوای فعال، آمادهٔ بازبینی و قفل‌شده از هم جدا نمایش داده می‌شود."
                : "Active, review-ready and locked curriculum remain clearly separated."}
            </p>
          </article>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionIntro}>
            <span className={styles.kicker}>
              {fa ? "اولویت‌ها" : "Priorities"}
            </span>

            <h2>
              {fa ? "کارهایی که ارزش توجه دارند" : "Work that deserves attention"}
            </h2>

            <p>
              {fa
                ? "به‌جای فهرست بلند داده‌ها، فهمیو باید مهم‌ترین اقدام بعدی را برای معلم روشن کند."
                : "Instead of overwhelming teachers with raw data, Fahmio should make the next meaningful action obvious."}
            </p>
          </div>

          <div className={styles.attentionGrid}>
            {attentionItems.map((item) => (
              <a className={styles.attentionCard} href={item.href} key={item.href}>
                <div className={styles.attentionTop}>
                  <span className={styles.signalDot} />
                  <span>{fa ? "نیازمند توجه" : "Needs attention"}</span>
                </div>

                <h3>{fa ? item.titleFa : item.titleEn}</h3>
                <p>{fa ? item.textFa : item.textEn}</p>

                <span className={styles.inlineLink}>
                  {fa ? "بررسی" : "Review"}
                  <span aria-hidden="true">←</span>
                </span>
              </a>
            ))}
          </div>
        </section>

        <section className={styles.splitSection}>
          <article className={styles.teacherPanel}>
            <div className={styles.sectionIntro}>
              <span className={styles.kicker}>
                {fa ? "از کلاس تا اقدام" : "From class to action"}
              </span>

              <h2>
                {fa
                  ? "اطلاعات باید به تصمیم آموزشی ختم شود."
                  : "Evidence should end in an instructional decision."}
              </h2>
            </div>

            <ol className={styles.decisionFlow}>
              <li>
                <strong>{fa ? "کلاس" : "Class"}</strong>
                <span>{fa ? "کدام گروه نیاز به توجه دارد؟" : "Which group needs attention?"}</span>
              </li>
              <li>
                <strong>{fa ? "دانش‌آموز" : "Student"}</strong>
                <span>{fa ? "چه تغییری در یادگیری رخ داده؟" : "What changed in learning?"}</span>
              </li>
              <li>
                <strong>{fa ? "مهارت" : "Skill"}</strong>
                <span>{fa ? "شاهد اصلی چیست؟" : "What is the key evidence?"}</span>
              </li>
              <li>
                <strong>{fa ? "اقدام" : "Action"}</strong>
                <span>{fa ? "قدم آموزشی بعدی چیست؟" : "What should happen next?"}</span>
              </li>
            </ol>
          </article>

          <article className={styles.reviewPanel}>
            <span className={styles.kicker}>
              {fa ? "کنترل کیفیت آموزشی" : "Instructional quality"}
            </span>

            <h2>
              {fa
                ? "فعال‌سازی فقط بعد از بازبینی معتبر."
                : "Activation only after valid review."}
            </h2>

            <p>
              {fa
                ? "فهمیو بین محتوای مهندسی‌شده و محتوای تأییدشده تفاوت روشن نگه می‌دارد. این مرز باید برای معلم قابل مشاهده و قابل اعتماد باشد."
                : "Fahmio keeps a clear distinction between engineered and human-approved curriculum. Teachers should always be able to trust that boundary."}
            </p>

            <a className={styles.ghostButton} href="/teacher/review/grade1">
              {fa ? "بازبینی پایه اول" : "Review Grade 1"}
            </a>
          </article>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}