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

export default function CurriculumPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "پایه‌ها و برنامهٔ درسی" : "Grades & curriculum"}
            </span>
            <h1>
              {fa
                ? "ساختار فهمیو از پایهٔ ۱ تا ۱۲ آماده می‌شود؛ محتوا فقط وقتی فعال است که واقعاً وارد گراف شده باشد."
                : "Fahmio is structured for grades 1–12, while content becomes active only after it truly exists in the curriculum graph."}
            </h1>
            <p>
              {fa
                ? "در وضعیت فعلی محصول، ریاضی پایهٔ هشتم تنها مجموعهٔ درسی دارای دادهٔ واقعی و گراف مهارت است. بقیه پایه‌ها در این صفحه به‌عنوان ساختار محصول نمایش داده می‌شوند، نه محتوای تکمیل‌شده."
                : "In the current product state, Grade 8 Mathematics is the only curriculum with real graph data. Other grades are represented as product structure, not as completed content."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "قاعدهٔ انتشار محتوا" : "Content publication rule"}</strong>
            <p>
              {fa
                ? "هیچ کتاب، فصل یا مهارتی صرفاً برای پر کردن رابط کاربری «فعال» اعلام نمی‌شود. وضعیت فعال باید پشتوانهٔ داده و اعتبارسنجی داشته باشد."
                : "No book, chapter or skill is marked active just to fill the interface. Active status requires backed curriculum data and validation."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.stageGrid}>
            {educationStages.map((stage) => (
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
                      {fa ? gradeLabel(grade, "fa") : grade}
                    </span>
                  ))}
                </div>
              </article>
            ))}
          </div>

          <div className={styles.activeBook}>
            <strong>
              {fa
                ? `محتوای فعال فعلی: ${activeCurriculum.bookFa}`
                : `Current active content: ${activeCurriculum.bookEn}`}
            </strong>
            <span>
              {fa
                ? "گراف مهارت، تشخیص، تمرین تطبیقی و مسیرهای مرتبط با همین محتوای موجود قابل استفاده‌اند."
                : "The existing skill graph, diagnostics, adaptive practice and related flows are available for this curriculum."}
            </span>
          </div>

          <p className={styles.notice}>
            {fa
              ? "فهرست رسمی کتاب‌های سایر پایه‌ها در مرحلهٔ Curriculum Expansion از منبع رسمی استخراج و سپس وارد ساختار داده می‌شود؛ این Preview آن فهرست را حدس نمی‌زند."
              : "Official textbook lists for the remaining grades will be sourced and imported during Curriculum Expansion; this Preview does not invent them."}
          </p>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
