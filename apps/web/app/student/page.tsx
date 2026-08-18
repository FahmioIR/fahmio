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
              {fa ? "مسیر دانش‌آموز" : "Student path"}
            </span>
            <h1>
              {fa
                ? "اول پایه را مشخص کن؛ بعد فهمیو نقطهٔ شروع یادگیری را پیدا می‌کند."
                : "Start with your grade; Fahmio then identifies where learning should begin."}
            </h1>
            <p>
              {fa
                ? "این صفحه معماری انتخاب پایه را از اول تا دوازدهم نشان می‌دهد. در حال حاضر فقط ریاضی پایهٔ هشتم محتوای فعال واقعی دارد."
                : "This page establishes grade selection from 1 through 12. At present, only Grade 8 Mathematics has real active curriculum content."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "بعد از انتخاب پایه" : "After grade selection"}</strong>
            <p>
              {fa
                ? "مسیر نهایی شامل انتخاب درس، ارزیابی تشخیصی، مدل مهارت، تمرین تطبیقی و راهنمای سقراطی خواهد بود."
                : "The final flow includes subject selection, diagnostic assessment, skill state, adaptive practice and Socratic guidance."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.cardGrid}>
            {educationStages.flatMap((stage) =>
              stage.grades.map((grade) => {
                const active = grade === activeCurriculum.grade;

                return (
                  <article className={styles.card} key={grade}>
                    <span className={styles.eyebrow}>{stageTitle(stage, language)}</span>
                    <h3>{gradeLabel(grade, language)}</h3>
                    <StatusPill active={active} language={language} />

                    {active ? (
                      <>
                        <p>
                          {fa
                            ? `درس فعال: ${activeCurriculum.subjectFa}`
                            : `Active subject: ${activeCurriculum.subjectEn}`}
                        </p>
                        <div className={styles.actionRow}>
                          <a className={styles.primaryAction} href="/learn">
                            {fa ? "شروع تجربهٔ یادگیری" : "Start learning"}
                          </a>
                          <a className={styles.secondaryAction} href="/practice">
                            {fa ? "تمرین تطبیقی" : "Adaptive practice"}
                          </a>
                        </div>
                      </>
                    ) : (
                      <p>
                        {fa
                          ? "ساختار این پایه آماده شده، اما محتوای رسمی هنوز وارد گراف فهمیو نشده است."
                          : "The grade structure is ready, but official curriculum content has not yet been imported into Fahmio's graph."}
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
