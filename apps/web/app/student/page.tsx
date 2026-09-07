"use client";

import {
  activeCurriculum,
  educationStages,
  gradeLabel,
  stageTitle,
} from "../product-foundation-data";
import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  StatusPill,
  useProductLanguage,
} from "../product-foundation-ui";

type GradeOneSubject = {
  id: "math" | "science";
  titleFa: string;
  titleEn: string;
  summaryFa: string;
  summaryEn: string;
  metrics: Array<{
    valueFa: string;
    valueEn: string;
    labelFa: string;
    labelEn: string;
  }>;
};

const gradeOneSubjects: GradeOneSubject[] = [
  {
    id: "math",
    titleFa: "ریاضی پایه اول",
    titleEn: "Grade 1 Mathematics",
    summaryFa:
      "منبع رسمی، ساختار برنامهٔ درسی، گراف مهارت و بانک تشخیص و تمرین ساخته شده‌اند؛ مسیر دانش‌آموزی تا تکمیل بازبینی انسانی معتبر بسته می‌ماند.",
    summaryEn:
      "Official source, curriculum structure, skill graph and diagnostic/practice foundation exist; learner activation remains blocked until genuine qualified-human review is complete.",
    metrics: [
      {
        valueFa: "آماده",
        valueEn: "Ready",
        labelFa: "زیرساخت مهندسی",
        labelEn: "Engineering foundation",
      },
      {
        valueFa: "بسته",
        valueEn: "Blocked",
        labelFa: "فعال‌سازی دانش‌آموز",
        labelEn: "Learner activation",
      },
    ],
  },
  {
    id: "science",
    titleFa: "علوم تجربی پایه اول",
    titleEn: "Grade 1 Science",
    summaryFa:
      "۱۴ درس، ۲۷ مهارت و ۵۴ آیتم ارزیابی مهندسی شده‌اند. کنترل کیفیت خودکار کامل است، اما تأیید انسانی واقعی هنوز انجام نشده است.",
    summaryEn:
      "14 lessons, 27 skills and 54 assessment items are engineered. Automated QA is complete, while genuine qualified-human acceptance is still pending.",
    metrics: [
      {
        valueFa: "۱۴",
        valueEn: "14",
        labelFa: "درس",
        labelEn: "Lessons",
      },
      {
        valueFa: "۲۷",
        valueEn: "27",
        labelFa: "مهارت",
        labelEn: "Skills",
      },
      {
        valueFa: "۵۴",
        valueEn: "54",
        labelFa: "ارزیابی",
        labelEn: "Assessments",
      },
    ],
  },
];

export default function StudentPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "مسیر یادگیری دانش‌آموز" : "Learner journey"}
            </span>

            <h1>
              {fa
                ? "یک نقطهٔ شروع روشن برای یادگیری؛ بدون فعال‌کردن محتوای تأییدنشده."
                : "A clear learning entry point without activating unreviewed curriculum."}
            </h1>

            <p>
              {fa
                ? "فهمیو وضعیت واقعی هر برنامهٔ درسی را نمایش می‌دهد. مسیرهای آماده قابل استفاده‌اند و برنامه‌هایی که هنوز بازبینی انسانی معتبر ندارند، شفاف و بسته باقی می‌مانند."
                : "Fahmio exposes the real state of each curriculum. Ready learning paths are usable, while curricula awaiting genuine human review remain visibly blocked."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>
              {fa ? "مسیر اصلی دانش‌آموز" : "Core learner flow"}
            </strong>

            <p>
              {fa
                ? "یادگیری ← تشخیص ← وضعیت مهارت ← تمرین تطبیقی ← راهنمای سقراطی"
                : "Learn → diagnose → skill state → adaptive practice → Socratic guidance"}
            </p>

            <div className={styles.actionRow}>
              <a className={styles.primaryAction} href="/learn">
                {fa ? "ورود به یادگیری فعال" : "Open active learning"}
              </a>

              <a className={styles.secondaryAction} href="/curriculum">
                {fa ? "مشاهدهٔ برنامهٔ درسی" : "View curriculum"}
              </a>
            </div>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionHeading}>
            <span className={styles.eyebrow}>
              {fa ? "مسیر فعال" : "Active learning path"}
            </span>

            <h2>
              {fa
                ? "ریاضی پایه هشتم؛ چرخهٔ کامل یادگیری آزمایشی"
                : "Grade 8 Mathematics · integrated learning cycle"}
            </h2>

            <p>
              {fa
                ? "این مسیر در حال حاضر کامل‌ترین اجرای یکپارچهٔ فهمیو را دارد و یادگیری، تمرین و راهنمای آموزشی را در یک چرخهٔ قابل آزمایش به هم متصل می‌کند."
                : "This is currently Fahmio's most complete runtime path, connecting Learn, Practice and Tutor into one testable learning cycle."}
            </p>
          </div>

          <div className={styles.cardGrid}>
            <article className={styles.card}>
              <span className={styles.eyebrow}>
                {fa ? "مرحله ۱" : "Step 1"}
              </span>

              <h3>{fa ? "یادگیری و تشخیص" : "Learn & diagnose"}</h3>

              <p>
                {fa
                  ? "وضعیت دانش‌آموز، مهارت بعدی، سؤال تشخیصی و تغییر برآورد تسلط را در یک مسیر مشاهده کن."
                  : "Load learner state, identify the next skill, answer a diagnostic and observe mastery-state changes."}
              </p>

              <div className={styles.actionRow}>
                <a className={styles.primaryAction} href="/learn">
                  {fa ? "شروع یادگیری" : "Start learning"}
                </a>
              </div>
            </article>

            <article className={styles.card}>
              <span className={styles.eyebrow}>
                {fa ? "مرحله ۲" : "Step 2"}
              </span>

              <h3>{fa ? "تمرین تطبیقی" : "Adaptive practice"}</h3>

              <p>
                {fa
                  ? "بر اساس وضعیت مهارت و شواهد پاسخ، اقدام بعدی و آیتم مناسب تمرین تعیین می‌شود."
                  : "Skill state and response evidence drive the next adaptive action and practice-item resolution."}
              </p>

              <div className={styles.actionRow}>
                <a className={styles.primaryAction} href="/practice">
                  {fa ? "ورود به تمرین" : "Open practice"}
                </a>
              </div>
            </article>

            <article className={styles.card}>
              <span className={styles.eyebrow}>
                {fa ? "مرحله ۳" : "Step 3"}
              </span>

              <h3>{fa ? "راهنمای سقراطی" : "Socratic guidance"}</h3>

              <p>
                {fa
                  ? "راهنما به‌جای لو دادن پاسخ نهایی، با سؤال و راهنمایی مرحله‌ای مسیر فکر کردن را جلو می‌برد."
                  : "The tutor advances reasoning with staged questions and hints instead of revealing the final answer."}
              </p>

              <div className={styles.actionRow}>
                <a className={styles.primaryAction} href="/tutor">
                  {fa ? "باز کردن راهنما" : "Open tutor"}
                </a>
              </div>
            </article>
          </div>

          <p className={styles.notice}>
            {fa
              ? "این مسیر اجرایی هنوز ماهیت آزمایشی و مهندسی دارد و نباید به‌عنوان سامانهٔ آمادهٔ تصمیم‌گیری پرریسک معرفی شود."
              : "This runtime remains an engineering/test experience and must not be represented as production-ready or suitable for high-stakes decisions."}
          </p>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionHeading}>
            <span className={styles.eyebrow}>
              {fa ? "پایه اول" : "Grade 1"}
            </span>

            <h2>
              {fa
                ? "ریاضی و علوم پایه اول؛ محصول ساخته شده، فعال‌سازی محافظت‌شده"
                : "Grade 1 Math & Science · engineered, guarded activation"}
            </h2>

            <p>
              {fa
                ? "فهمیو پیشرفت مهندسی را پنهان نمی‌کند، اما کنترل کیفیت خودکار را جای تأیید انسانی واقعی جا نمی‌زند."
                : "Fahmio exposes engineering progress without representing synthetic QA as genuine human acceptance."}
            </p>
          </div>

          <div className={styles.cardGrid}>
            {gradeOneSubjects.map((subject) => (
              <article className={styles.card} key={subject.id}>
                <span className={styles.eyebrow}>
                  {fa ? "در انتظار تأیید انسانی" : "Human acceptance pending"}
                </span>

                <h3>{fa ? subject.titleFa : subject.titleEn}</h3>

                <p>{fa ? subject.summaryFa : subject.summaryEn}</p>

                <div className={styles.cardGrid}>
                  {subject.metrics.map((metric) => (
                    <div className={styles.card} key={metric.labelEn}>
                      <strong>{fa ? metric.valueFa : metric.valueEn}</strong>
                      <p>{fa ? metric.labelFa : metric.labelEn}</p>
                    </div>
                  ))}
                </div>

                <div className={styles.actionRow}>
                  <a className={styles.secondaryAction} href="/curriculum">
                    {fa
                      ? "مشاهدهٔ وضعیت برنامهٔ درسی"
                      : "View curriculum status"}
                  </a>
                </div>
              </article>
            ))}
          </div>

          <p className={styles.notice}>
            {fa
              ? "ورود مستقیم ریاضی یا علوم پایه اول به بخش‌های یادگیری، تمرین و راهنمای آموزشی عمداً غیرفعال است تا تصمیم بازبینی و پذیرش واقعی ثبت شود."
              : "Direct Grade 1 entry into Learn / Practice / Tutor is intentionally disabled until genuine review and acceptance evidence exists."}
          </p>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionHeading}>
            <span className={styles.eyebrow}>
              {fa ? "نقشهٔ توسعه" : "Curriculum map"}
            </span>

            <h2>
              {fa ? "تمام پایه‌های تحصیلی" : "All education grades"}
            </h2>
          </div>

          <div className={styles.cardGrid}>
            {educationStages.flatMap((stage) =>
              stage.grades.map((grade) => {
                const active = grade === activeCurriculum.grade;
                const gradeOne = grade === 1;

                return (
                  <article className={styles.card} key={grade}>
                    <span className={styles.eyebrow}>
                      {stageTitle(stage, language)}
                    </span>

                    <h3>{gradeLabel(grade, language)}</h3>

                    <StatusPill
                      active={active}
                      language={language}
                    />

                    {active ? (
                      <>
                        <p>
                          {fa
                            ? `مسیر فعال فعلی: ${activeCurriculum.subjectFa}`
                            : `Current active path: ${activeCurriculum.subjectEn}`}
                        </p>

                        <div className={styles.actionRow}>
                          <a
                            className={styles.primaryAction}
                            href="/learn"
                          >
                            {fa ? "شروع" : "Start"}
                          </a>

                          <a
                            className={styles.secondaryAction}
                            href="/practice"
                          >
                            {fa ? "تمرین" : "Practice"}
                          </a>

                          <a
                            className={styles.secondaryAction}
                            href="/tutor"
                          >
                            {fa ? "راهنما" : "Tutor"}
                          </a>
                        </div>
                      </>
                    ) : gradeOne ? (
                      <>
                        <p>
                          {fa
                            ? "ریاضی و علوم این پایه دارای زیرساخت واقعی برنامهٔ درسی هستند، اما مسیر اجرایی دانش‌آموزی آن‌ها تا تأیید انسانی معتبر بسته است."
                            : "Mathematics and Science have real curriculum engineering foundations, while learner runtime remains blocked pending genuine human acceptance."}
                        </p>

                        <div className={styles.actionRow}>
                          <a
                            className={styles.secondaryAction}
                            href="/curriculum"
                          >
                            {fa ? "مشاهدهٔ پیشرفت" : "View progress"}
                          </a>
                        </div>
                      </>
                    ) : (
                      <p>
                        {fa
                          ? "ساختار این پایه در نقشهٔ محصول وجود دارد، اما برنامهٔ درسی عملیاتی هنوز تکمیل نشده است."
                          : "This grade exists in the product map, but its operational curriculum is not complete yet."}
                      </p>
                    )}
                  </article>
                );
              }),
            )}
          </div>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
