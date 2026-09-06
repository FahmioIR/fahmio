"use client";

import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

type Subject = {
  titleFa: string;
  titleEn: string;
  summaryFa: string;
  summaryEn: string;
  metrics: Array<{ valueFa: string; valueEn: string; labelFa: string; labelEn: string }>;
};

const subjects: Subject[] = [
  {
    titleFa: "ریاضی پایه اول",
    titleEn: "Grade 1 Mathematics",
    summaryFa: "منبع رسمی، ساختار برنامهٔ درسی، گراف مهارت و بانک تشخیص و تمرین آماده‌اند؛ فعال‌سازی دانش‌آموز تا ثبت بازبینی انسانی معتبر بسته می‌ماند.",
    summaryEn: "Official source, curriculum structure, skill graph and diagnostic/practice foundation are ready; learner activation remains blocked pending genuine qualified-human review.",
    metrics: [
      { valueFa: "آماده", valueEn: "Ready", labelFa: "مهندسی", labelEn: "Engineering" },
      { valueFa: "بسته", valueEn: "Blocked", labelFa: "فعال‌سازی", labelEn: "Activation" },
    ],
  },
  {
    titleFa: "علوم تجربی پایه اول",
    titleEn: "Grade 1 Science",
    summaryFa: "۱۴ درس، ۲۷ مهارت و ۵۴ آیتم ارزیابی مهندسی شده‌اند و بستهٔ بازبینی انسانی آماده است.",
    summaryEn: "14 lessons, 27 skills and 54 assessment items are engineered with a qualified-human review package ready.",
    metrics: [
      { valueFa: "۱۴", valueEn: "14", labelFa: "درس", labelEn: "Lessons" },
      { valueFa: "۲۷", valueEn: "27", labelFa: "مهارت", labelEn: "Skills" },
      { valueFa: "۵۴", valueEn: "54", labelFa: "ارزیابی", labelEn: "Assessments" },
    ],
  },
  {
    titleFa: "آموزش قرآن پایه اول",
    titleEn: "Grade 1 Quran",
    summaryFa: "۸ درس رسمی به ۸ مهارت فهمیو نگاشت شده‌اند؛ پوشش ساختار به مهارت ۱۰۰٪ است و بسته ارزیابی و بازبینی آماده است.",
    summaryEn: "8 verified lessons map to 8 Fahmio-authored skills with 100% structure-to-skill coverage and review-ready assessment packaging.",
    metrics: [
      { valueFa: "۸", valueEn: "8", labelFa: "درس", labelEn: "Lessons" },
      { valueFa: "۸", valueEn: "8", labelFa: "مهارت", labelEn: "Skills" },
      { valueFa: "۱۰۰٪", valueEn: "100%", labelFa: "پوشش", labelEn: "Coverage" },
    ],
  },
  {
    titleFa: "فارسی پایه اول",
    titleEn: "Grade 1 Persian",
    summaryFa: "۲۲ درس رسمی به ۲۲ مهارت خواندن و نشانه نگاشت شده‌اند؛ سه ارجاع صفحهٔ حل‌نشده عمداً حدس زده نشده‌اند.",
    summaryEn: "22 verified lessons map to 22 reading/grapheme skills; three unresolved official page references remain explicitly unguessed.",
    metrics: [
      { valueFa: "۲۲", valueEn: "22", labelFa: "درس", labelEn: "Lessons" },
      { valueFa: "۲۲", valueEn: "22", labelFa: "مهارت", labelEn: "Skills" },
      { valueFa: "۱۰۰٪", valueEn: "100%", labelFa: "پوشش", labelEn: "Coverage" },
    ],
  },
  {
    titleFa: "نگارش فارسی پایه اول",
    titleEn: "Grade 1 Persian Writing",
    summaryFa: "۲۲ درس رسمی به ۲۲ مهارت نوشتن و درست‌نویسی نگاشت شده‌اند؛ پوشش مهندسی کامل و بسته بازبینی آماده است.",
    summaryEn: "22 verified lessons map to 22 writing/orthography skills with complete engineering coverage and a review-ready package.",
    metrics: [
      { valueFa: "۲۲", valueEn: "22", labelFa: "درس", labelEn: "Lessons" },
      { valueFa: "۲۲", valueEn: "22", labelFa: "مهارت", labelEn: "Skills" },
      { valueFa: "۱۰۰٪", valueEn: "100%", labelFa: "پوشش", labelEn: "Coverage" },
    ],
  },
];

export default function GradeOnePage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>{fa ? "پایه اول" : "Grade 1"}</span>
            <h1>{fa ? "پنج کتاب پایه اول؛ مهندسی کامل، فعال‌سازی محافظت‌شده" : "Five Grade 1 curricula · engineering complete, activation guarded"}</h1>
            <p>
              {fa
                ? "فهمیو اکنون برای ریاضی، علوم، قرآن، فارسی و نگارش پایه اول منبع و ساختار رسمی، گراف مهارت، بسته ارزیابی و مسیر بازبینی دارد. هیچ برنامه‌ای که هنوز تأیید انسانی معتبر ندارد به‌صورت مصنوعی فعال نمی‌شود."
                : "Fahmio now has official-source structure, skill graphs, assessment packaging and review gates for Grade 1 Math, Science, Quran, Persian and Persian Writing. No curriculum awaiting genuine human acceptance is artificially activated."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "وضعیت انتشار" : "Release state"}</strong>
            <p>{fa ? "مهندسی آماده ← بازبینی انسانی در انتظار ← اجرای محصول قفل" : "Engineering Ready → Human Review Pending → Runtime Locked"}</p>
            <div className={styles.actionRow}>
              <a className={styles.primaryAction} href="/student">{fa ? "مرکز دانش‌آموز" : "Student hub"}</a>
              <a className={styles.secondaryAction} href="/curriculum">{fa ? "برنامهٔ درسی" : "Curriculum"}</a>
            </div>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionHeading}>
            <span className={styles.eyebrow}>{fa ? "پوشش پایه اول" : "Grade 1 coverage"}</span>
            <h2>{fa ? "وضعیت واقعی هر کتاب" : "Real readiness by curriculum"}</h2>
            <p>{fa ? "تمام اعداد این صفحه از خروجی‌های مهندسی‌شده و دروازه‌های کنترلی فعلی محصول می‌آیند؛ تأیید انسانی جعل نشده است." : "All figures reflect current engineered artifacts and release gates; qualified-human acceptance is not fabricated."}</p>
          </div>

          <div className={styles.cardGrid}>
            {subjects.map((subject) => (
              <article className={styles.card} key={subject.titleEn}>
                <span className={styles.eyebrow}>{fa ? "در انتظار تأیید انسانی" : "Human acceptance pending"}</span>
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
              </article>
            ))}
          </div>

          <p className={styles.notice}>
            {fa
              ? "ورود مستقیم برنامه‌های پایه اول به بخش‌های یادگیری، تمرین و دستیار آموزشی تا تکمیل بازبینی انسانی واجدصلاحیت عمداً غیرفعال است. مسیر فعال فعلی ریاضی پایه هشتم بدون تغییر باقی می‌ماند."
              : "Direct Grade 1 entry into Learn / Practice / Tutor remains intentionally disabled until qualified-human review is complete. The existing Grade 8 Mathematics runtime remains unchanged."}
          </p>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
