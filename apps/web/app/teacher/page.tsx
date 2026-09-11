"use client";

import styles from "../role-experience.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

const priorityItems = [
  {
    statusFa: "آمادهٔ بررسی",
    statusEn: "Ready to review",
    titleFa: "شواهد یادگیری قابل بررسی",
    titleEn: "Reviewable learning evidence",
    textFa: "اگر شواهد واقعی ثبت شده باشد، آن‌ها را مرور کن و قدم آموزشی بعدی را بر همان اساس مشخص کن.",
    textEn: "When real evidence is available, review it and choose the next instructional action from that evidence.",
    actionFa: "مرور شواهد",
    actionEn: "Review evidence",
    href: "/teacher/review",
  },
  {
    statusFa: "در انتظار تأیید انسانی",
    statusEn: "Awaiting human approval",
    titleFa: "محتوای پایه اول",
    titleEn: "Grade 1 curriculum",
    textFa: "پیش از فعال‌شدن برای دانش‌آموز، وضعیت محتوای پایه اول را بازبینی کن.",
    textEn: "Review Grade 1 curriculum status before learner activation.",
    actionFa: "بازبینی پایه اول",
    actionEn: "Review Grade 1",
    href: "/teacher/review/grade1",
  },
  {
    statusFa: "مرجع برنامهٔ درسی",
    statusEn: "Curriculum reference",
    titleFa: "مسیرها و وضعیت محتوا",
    titleEn: "Paths and curriculum state",
    textFa: "محتوای فعال، در حال بازبینی و قفل‌شده را در نمای برنامهٔ درسی مقایسه کن.",
    textEn: "Compare active, review-pending and locked content in the curriculum view.",
    actionFa: "مشاهدهٔ برنامهٔ درسی",
    actionEn: "Open curriculum",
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
                ? "از شواهد یادگیری به اقدام آموزشی برس."
                : "Turn learning evidence into instructional action."}
            </h1>

            <p>
              {fa
                ? "فهمیو مهم‌ترین موارد نیازمند توجه، وضعیت برنامهٔ درسی و مسیر بازبینی را در یک نمای واحد کنار هم می‌گذارد تا تصمیم بعدی سریع و روشن باشد."
                : "Fahmio brings priority items, curriculum state and review paths into one workspace so the next decision is clear."}
            </p>

            <div className={styles.heroActions}>
              <a className={styles.primaryButton} href="/teacher/review">
                {fa ? "شروع مرور شواهد" : "Review learning evidence"}
                <span aria-hidden="true">{fa ? "←" : "→"}</span>
              </a>

              <a className={styles.ghostButton} href="/teacher/review/grade1">
                {fa ? "بازبینی پایه اول" : "Review Grade 1"}
              </a>
            </div>
          </div>

          <aside className={styles.teacherSummary}>
            <span className={styles.kicker}>{fa ? "نمای تصمیم" : "Decision view"}</span>

            <div className={styles.teacherMetric}>
              <strong>{fa ? "اولویت فعلی" : "Current priority"}</strong>
              <span>{fa ? "مرور شواهد و تعیین قدم آموزشی بعدی" : "Review evidence and choose the next instructional action"}</span>
            </div>

            <div className={styles.teacherMetric}>
              <strong>{fa ? "مسیر یادگیری قابل بررسی" : "Reviewable learning path"}</strong>
              <span>{fa ? "پس از ثبت شواهد واقعی مشخص می‌شود" : "Resolved when real evidence is recorded"}</span>
            </div>

            <div className={styles.teacherMetric}>
              <strong>{fa ? "محتوای در انتظار بازبینی" : "Curriculum awaiting review"}</strong>
              <span>{fa ? "پایه اول؛ فعال‌سازی دانش‌آموزی قفل است" : "Grade 1; learner activation remains locked"}</span>
            </div>
          </aside>
        </section>

        <section className={styles.teacherOverview} aria-label={fa ? "چرخه تصمیم آموزشی" : "Instructional decision cycle"}>
          <article className={styles.overviewCard}>
            <span>{fa ? "۱. مشاهده" : "1. Observe"}</span>
            <strong>{fa ? "شاهد را ببین" : "Inspect evidence"}</strong>
            <p>{fa ? "پاسخ‌ها و وضعیت مهارت را به‌عنوان نقطه شروع بررسی کن." : "Start from learner responses and skill state."}</p>
          </article>

          <article className={styles.overviewCard}>
            <span>{fa ? "۲. تصمیم" : "2. Decide"}</span>
            <strong>{fa ? "مسئله را مشخص کن" : "Identify the need"}</strong>
            <p>{fa ? "مشخص کن چه چیزی واقعاً نیاز به توجه آموزشی دارد." : "Determine what genuinely needs instructional attention."}</p>
          </article>

          <article className={styles.overviewCard}>
            <span>{fa ? "۳. اقدام" : "3. Act"}</span>
            <strong>{fa ? "قدم بعدی را انتخاب کن" : "Choose the next action"}</strong>
            <p>{fa ? "مرور، تمرین یا ادامه مسیر را بر اساس شواهد انتخاب کن." : "Choose review, practice or progression based on evidence."}</p>
          </article>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionIntro}>
            <span className={styles.kicker}>{fa ? "صف اولویت‌ها" : "Priority queue"}</span>
            <h2>{fa ? "کار بعدی معلم باید روشن باشد" : "The teacher's next action should be obvious"}</h2>
            <p>{fa ? "در این نسخه فقط وضعیت‌هایی نمایش داده می‌شوند که محصول واقعاً می‌تواند پشتیبانی کند؛ هیچ آمار کلاس یا دانش‌آموز ساختگی نمایش داده نمی‌شود." : "This view only shows states the product can actually support; no classroom or learner analytics are fabricated."}</p>
          </div>

          <div className={styles.attentionGrid}>
            {priorityItems.map((item) => (
              <a className={styles.attentionCard} href={item.href} key={item.href}>
                <div className={styles.attentionTop}>
                  <span className={styles.signalDot} />
                  <span>{fa ? item.statusFa : item.statusEn}</span>
                </div>
                <h3>{fa ? item.titleFa : item.titleEn}</h3>
                <p>{fa ? item.textFa : item.textEn}</p>
                <span className={styles.inlineLink}>
                  {fa ? item.actionFa : item.actionEn}
                  <span aria-hidden="true">{fa ? "←" : "→"}</span>
                </span>
              </a>
            ))}
          </div>
        </section>

        <section className={styles.splitSection}>
          <article className={styles.teacherPanel}>
            <div className={styles.sectionIntro}>
              <span className={styles.kicker}>{fa ? "از کلاس تا اقدام" : "From class to action"}</span>
              <h2>{fa ? "هر سیگنال باید به یک تصمیم قابل توضیح ختم شود." : "Every signal should end in an explainable decision."}</h2>
            </div>

            <ol className={styles.decisionFlow}>
              <li><strong>{fa ? "کلاس" : "Class"}</strong><span>{fa ? "کدام مسیر یا گروه باید بررسی شود؟" : "Which path or group should be reviewed?"}</span></li>
              <li><strong>{fa ? "دانش‌آموز" : "Student"}</strong><span>{fa ? "چه تغییری در یادگیری دیده می‌شود؟" : "What changed in learning?"}</span></li>
              <li><strong>{fa ? "مهارت" : "Skill"}</strong><span>{fa ? "کدام شاهد این وضعیت را پشتیبانی می‌کند؟" : "Which evidence supports this state?"}</span></li>
              <li><strong>{fa ? "اقدام" : "Action"}</strong><span>{fa ? "قدم آموزشی بعدی چیست؟" : "What is the next instructional action?"}</span></li>
            </ol>
          </article>

          <article className={styles.reviewPanel}>
            <span className={styles.kicker}>{fa ? "اعتماد آموزشی" : "Instructional trust"}</span>
            <h2>{fa ? "فعال‌سازی محتوا فقط بعد از بازبینی معتبر." : "Curriculum activates only after valid review."}</h2>
            <p>{fa ? "محتوای پایه اول تا ثبت تأیید انسانی معتبر وارد مسیر یادگیری قابل بررسی نمی‌شود. این مرز در فهمیو عمداً شفاف و قفل‌شده باقی می‌ماند." : "Grade 1 content does not enter the active learner path until valid human approval is recorded. Fahmio keeps that boundary explicit and locked."}</p>
            <a className={styles.ghostButton} href="/teacher/review/grade1">{fa ? "بررسی وضعیت پایه اول" : "Review Grade 1 status"}</a>
          </article>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
