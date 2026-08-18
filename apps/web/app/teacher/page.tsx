"use client";

import {
  activeCurriculum,
  educationStages,
  gradeLabel,
  stageDescription,
  stageTitle,
} from "../product-foundation-data";
import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  StatusPill,
  useProductLanguage,
} from "../product-foundation-ui";

export default function TeacherPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "مسیر معلم" : "Teacher path"}
            </span>
            <h1>
              {fa
                ? "معلم باید پایه‌ها و درس‌های خودش را تعریف کند؛ بعد دادهٔ دانش‌آموزها معنا پیدا می‌کند."
                : "Teachers define their grades and subjects first; learner evidence becomes meaningful in that context."}
            </h1>
            <p>
              {fa
                ? "این Foundation ساختار انتخاب دوره و پایه را آماده می‌کند. اتصال این انتخاب‌ها به حساب واقعی معلم و کلاس‌ها در فاز Auth + Teacher Workspace انجام می‌شود."
                : "This Foundation establishes stage and grade selection. Persisting those choices to a real teacher account and classrooms belongs to the Auth + Teacher Workspace phase."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "وضعیت فعلی پنل معلم" : "Current teacher workspace"}</strong>
            <p>
              {fa
                ? "Teacher Review موجود یک محیط تخصصی/دمو برای مرور محتوا و شواهد است؛ این صفحه جای آن را نمی‌گیرد و لایهٔ نقش و onboarding را به محصول اضافه می‌کند."
                : "The existing Teacher Review is a specialist/demo review environment. This page does not replace it; it adds the missing role and onboarding layer."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.stageGrid}>
            {educationStages.map((stage) => {
              const active = stage.grades.includes(activeCurriculum.grade);

              return (
                <article className={styles.card} key={stage.id}>
                  <h3>{stageTitle(stage, language)}</h3>
                  <p>{stageDescription(stage, language)}</p>
                  <div className={styles.gradeRow}>
                    {stage.grades.map((grade) => (
                      <span
                        className={`${styles.gradeChip} ${
                          grade === activeCurriculum.grade ? styles.gradeActive : ""
                        }`}
                        key={grade}
                      >
                        {gradeLabel(grade, language)}
                      </span>
                    ))}
                  </div>
                  <StatusPill active={active} language={language} />
                </article>
              );
            })}
          </div>

          <div className={styles.actionRow}>
            <a className={styles.primaryAction} href="/teacher/review">
              {fa ? "باز کردن Teacher Review فعلی" : "Open current Teacher Review"}
            </a>
            <a className={styles.secondaryAction} href="/curriculum">
              {fa ? "مشاهدهٔ برنامهٔ درسی" : "View curriculum structure"}
            </a>
          </div>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
