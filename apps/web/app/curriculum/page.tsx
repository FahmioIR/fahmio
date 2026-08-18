"use client";

import {
  activeCurriculum,
  educationStages,
  gradeLabel,
  stageDescription,
  stageTitle,
} from "../product-foundation-data";
import styles from "../product-foundation.module.css";
import curriculumStyles from "./curriculum.module.css";
import {
  ProductFooter,
  ProductHeader,
  StatusPill,
  useProductLanguage,
} from "../product-foundation-ui";

const gradeOneBooks = [
  {
    code: "101",
    titleFa: "آموزش قرآن",
    titleEn: "Quran Education",
    pages: 96,
    isbn: "978-964-05-1981-3",
  },
  {
    code: "103",
    titleFa: "فارسی",
    titleEn: "Persian",
    pages: 120,
    isbn: "978-964-05-1984-4",
  },
  {
    code: "104",
    titleFa: "نگارش فارسی",
    titleEn: "Persian Writing",
    pages: 144,
    isbn: "978-964-05-1985-1",
  },
  {
    code: "105",
    titleFa: "ریاضی",
    titleEn: "Mathematics",
    pages: 184,
    isbn: "978-964-05-1983-7",
  },
  {
    code: "106",
    titleFa: "علوم تجربی",
    titleEn: "Science",
    pages: 104,
    isbn: "978-964-05-1989-9",
  },
] as const;

const toPersianDigits = (value: string | number) =>
  String(value).replace(/\d/g, (digit) => "۰۱۲۳۴۵۶۷۸۹"[Number(digit)]);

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
                ? "برنامهٔ درسی فهمیو پایه‌به‌پایه و فقط با منبع واقعی ساخته می‌شود."
                : "Fahmio expands curriculum grade by grade, using real source material only."}
            </h1>
            <p>
              {fa
                ? "پایه اول اکنون با پنج کتاب رسمی سال تحصیلی ۱۴۰۵–۱۴۰۶ در مرحلهٔ ثبت منبع قرار دارد. ریاضی پایهٔ هشتم همچنان تنها مجموعه‌ای است که گراف مهارت فعال و دادهٔ یادگیری کامل‌تر دارد."
                : "Grade 1 now has a five-book official-source batch for academic year 1405–1406. Grade 8 Mathematics remains the only curriculum with an active skill graph and deeper learning data."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "قاعدهٔ انتشار محتوا" : "Content publication rule"}</strong>
            <p>
              {fa
                ? "دریافت PDF به معنی فعال شدن گراف مهارت نیست. هر کتاب ابتدا با هش، هویت منبع و ساختار رسمی ثبت می‌شود و سپس وارد مرحلهٔ تحلیل برنامهٔ درسی می‌شود."
                : "Receiving a PDF does not activate a skill graph. Each book is first hash-locked and source-registered before curriculum analysis begins."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={curriculumStyles.batchHeader}>
            <div>
              <span className={curriculumStyles.batchKicker}>
                {fa ? "Batch 01 · منبع دریافت‌شده" : "Batch 01 · Source received"}
              </span>
              <h2>
                {fa
                  ? "پایه اول، سال تحصیلی ۱۴۰۵–۱۴۰۶"
                  : "Grade 1 · Academic year 1405–1406"}
              </h2>
              <p>
                {fa
                  ? "هر پنج PDF دریافت و با SHA256 قفل شده‌اند. اتصال دکمهٔ هر کتاب به PDF رسمی chap.sch.ir در گام بعد انجام می‌شود؛ فایل کتاب داخل Git فهمیو قرار نمی‌گیرد."
                  : "All five PDFs have been received and SHA256-locked. Exact official chap.sch.ir PDF links are bound in the next step; textbook binaries are not committed to Fahmio Git."}
              </p>
            </div>
            <StatusPill tone="ready">
              {fa ? "۵ کتاب از ۵ کتاب" : "5 of 5 books"}
            </StatusPill>
          </div>

          <div className={curriculumStyles.bookGrid}>
            {gradeOneBooks.map((book) => (
              <article className={curriculumStyles.bookCard} key={book.code}>
                <div className={curriculumStyles.bookTop}>
                  <span className={curriculumStyles.pdfBadge}>PDF</span>
                  <span className={curriculumStyles.bookCode}>
                    {fa
                      ? `کد کتاب ${toPersianDigits(book.code)}`
                      : `Book code ${book.code}`}
                  </span>
                </div>

                <h3>{fa ? book.titleFa : book.titleEn}</h3>

                <dl className={curriculumStyles.bookMeta}>
                  <div>
                    <dt>{fa ? "پایه" : "Grade"}</dt>
                    <dd>{fa ? "اول" : "1"}</dd>
                  </div>
                  <div>
                    <dt>{fa ? "سال تحصیلی" : "Academic year"}</dt>
                    <dd>{fa ? "۱۴۰۵–۱۴۰۶" : "1405–1406"}</dd>
                  </div>
                  <div>
                    <dt>{fa ? "چاپ" : "Edition"}</dt>
                    <dd>{fa ? "شانزدهم · ۱۴۰۵" : "16th · 1405"}</dd>
                  </div>
                  <div>
                    <dt>{fa ? "صفحات PDF" : "PDF pages"}</dt>
                    <dd>{fa ? toPersianDigits(book.pages) : book.pages}</dd>
                  </div>
                </dl>

                <span className={curriculumStyles.isbn}>ISBN {book.isbn}</span>

                <div className={curriculumStyles.bookActions}>
                  <span
                    className={curriculumStyles.pdfPending}
                    aria-label={
                      fa
                        ? "لینک PDF رسمی در مرحلهٔ بعد متصل می‌شود"
                        : "Exact official PDF link will be connected next"
                    }
                  >
                    {fa ? "PDF رسمی · اتصال در گام بعد" : "Official PDF · link next"}
                  </span>
                  <a
                    className={curriculumStyles.officialSource}
                    href="https://www.chap.sch.ir/"
                    target="_blank"
                    rel="noreferrer"
                  >
                    {fa ? "مرجع رسمی کتاب‌های درسی" : "Official textbook portal"}
                  </a>
                </div>
              </article>
            ))}
          </div>

          <p className={curriculumStyles.rightsNote}>
            {fa
              ? "فهمیو در این مرحله PDF کتاب‌ها را بازنشر نمی‌کند؛ هویت فایل‌ها، هش، کد کتاب و دادهٔ ساختاری را نگه می‌دارد و دسترسی عمومی PDF به منبع رسمی متصل خواهد شد."
              : "At this stage Fahmio does not redistribute textbook binaries; it keeps artifact identity, hashes, book codes and structured data, while public PDF access will point to the official source."}
          </p>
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
                ? `گراف مهارت فعال فعلی: ${activeCurriculum.bookFa}`
                : `Current active skill graph: ${activeCurriculum.bookEn}`}
            </strong>
            <span>
              {fa
                ? "پایه اول در مرحلهٔ ثبت منبع است؛ گراف مهارت آن بعد از تثبیت فهرست و ساختار رسمی هر کتاب ساخته می‌شود."
                : "Grade 1 is in source-registration state; its skill graph comes after official book structure is verified."}
            </span>
          </div>

          <p className={styles.notice}>
            {fa
              ? "توسعهٔ برنامهٔ درسی پایه‌به‌پایه انجام می‌شود. بعد از تکمیل پایه اول، همین قرارداد سال تحصیلی و ثبت منبع برای پایه دوم تکرار خواهد شد."
              : "Curriculum expansion proceeds grade by grade. After Grade 1, the same academic-year and source-registration contract will be used for Grade 2."}
          </p>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
