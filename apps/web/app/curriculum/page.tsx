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
import { curriculumPreviewData } from "./curriculum-preview-data";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

const gradeOneBooks = [
  {
    code: "101",
    titleFa: "آموزش قرآن",
    titleEn: "Quran Education",
    pages: 96,
    isbn: "978-964-05-1981-3",
    officialUrl:
      "http://chap.sch.ir/sites/default/files/lbooks/1405-1406/8/C101.pdf",
  },
  {
    code: "103",
    titleFa: "فارسی",
    titleEn: "Persian",
    pages: 120,
    isbn: "978-964-05-1984-4",
    officialUrl:
      "http://chap.sch.ir/sites/default/files/lbooks/1405-1406/8/C103.pdf",
  },
  {
    code: "104",
    titleFa: "نگارش فارسی",
    titleEn: "Persian Writing",
    pages: 144,
    isbn: "978-964-05-1985-1",
    officialUrl:
      "http://chap.sch.ir/sites/default/files/lbooks/1405-1406/8/C104.pdf",
  },
  {
    code: "105",
    titleFa: "ریاضی",
    titleEn: "Mathematics",
    pages: 184,
    isbn: "978-964-05-1983-7",
    officialUrl:
      "http://chap.sch.ir/sites/default/files/lbooks/1405-1406/8/C105.pdf",
  },
  {
    code: "106",
    titleFa: "علوم تجربی",
    titleEn: "Science",
    pages: 104,
    isbn: "978-964-05-1989-9",
    officialUrl:
      "http://chap.sch.ir/sites/default/files/lbooks/1405-1406/8/C106.pdf",
  },
] as const;

const toPersianDigits = (value: string | number) =>
  String(value).replace(/\d/g, (digit) => "۰۱۲۳۴۵۶۷۸۹"[Number(digit)]);

export default function CurriculumPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  const preview = curriculumPreviewData;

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
                ? "پایه اول با پنج کتاب رسمی سال تحصیلی ۱۴۰۵–۱۴۰۶ ثبت شده است. ریاضی پایه اول اکنون دارای گراف یادگیری و بانک اولیهٔ تشخیص و تمرین است، اما تا پایان بازبینی انسانی واجدصلاحیت وارد وضعیت فعال دانش‌آموزی نمی‌شود."
                : "Grade 1 is registered against five official textbooks for academic year 1405–1406. Grade 1 Mathematics now has a draft learning graph and diagnostic/practice bank, but it remains unavailable to learners until qualified human review is complete."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>
              {fa ? "قاعدهٔ انتشار محتوا" : "Content publication rule"}
            </strong>

            <p>
              {fa
                ? "دریافت PDF یا ساخته شدن گراف مهارت به معنی انتشار برای دانش‌آموز نیست. منبع، ساختار، گراف، آیتم‌ها، کنترل کیفیت و بازبینی انسانی هرکدام گیت مستقل دارند."
                : "Receiving a PDF or building a skill graph does not make curriculum learner-ready. Source registration, structure, graph, items, QA and qualified human review remain separate gates."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={curriculumStyles.batchHeader}>
            <div>
              <span className={curriculumStyles.batchKicker}>
                {fa
                  ? "Batch 01 · منبع دریافت‌شده"
                  : "Batch 01 · Source received"}
              </span>

              <h2>
                {fa
                  ? "پایه اول، سال تحصیلی ۱۴۰۵–۱۴۰۶"
                  : "Grade 1 · Academic year 1405–1406"}
              </h2>

              <p>
                {fa
                  ? "هر پنج PDF دریافت، با SHA256 قفل و به نسخهٔ دقیق رسمی chap.sch.ir متصل شده‌اند؛ فایل کتاب داخل Git فهمیو قرار نمی‌گیرد."
                  : "All five PDFs have been received, SHA256-locked, and bound to their exact official chap.sch.ir copies; textbook binaries are not committed to Fahmio Git."}
              </p>
            </div>

            <span className={styles.statusPlanned}>
              {fa ? "۵ کتاب از ۵ کتاب" : "5 of 5 books"}
            </span>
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

                <span className={curriculumStyles.isbn}>
                  ISBN {book.isbn}
                </span>

                <div className={curriculumStyles.bookActions}>
                  <a
                    className={curriculumStyles.officialSource}
                    href={book.officialUrl}
                    target="_blank"
                    rel="noreferrer"
                  >
                    {fa
                      ? "PDF رسمی · مشاهده در منبع رسمی"
                      : "Official PDF · open official source"}
                  </a>

                  <a
                    className={curriculumStyles.officialSource}
                    href="https://www.chap.sch.ir/"
                    target="_blank"
                    rel="noreferrer"
                  >
                    {fa
                      ? "مرجع رسمی کتاب‌های درسی"
                      : "Official textbook portal"}
                  </a>
                </div>
              </article>
            ))}
          </div>

          <p className={curriculumStyles.rightsNote}>
            {fa
              ? "فهمیو PDF کتاب‌ها را بازنشر نمی‌کند؛ هویت فایل، هش، کد کتاب و دادهٔ ساختاری را نگه می‌دارد و دسترسی عمومی PDF مستقیماً به نسخهٔ دقیق رسمی chap.sch.ir متصل است."
              : "Fahmio does not redistribute textbook binaries; it keeps artifact identity, hashes, book codes and structured data, while public PDF access points directly to the exact official chap.sch.ir copy."}
          </p>
        </section>

        {/* C1.8 — Internal curriculum intelligence preview */}
        <section className={styles.section}>
          <div className={curriculumStyles.batchHeader}>
            <div>
              <span className={curriculumStyles.batchKicker}>
                {fa
                  ? "C1.8 · پیش‌نمایش داخلی"
                  : "C1.8 · Internal preview"}
              </span>

              <h2>
                {fa
                  ? "پیش‌نمایش هوشمندی برنامهٔ درسی ریاضی پایه اول"
                  : "Grade 1 Mathematics curriculum intelligence preview"}
              </h2>

              <p>
                {fa
                  ? "این بخش فقط یک سطح مشاهدهٔ داخلی است. داده‌ها قابل مشاهده‌اند، اما هیچ وضعیت برنامهٔ درسی را تغییر نمی‌دهد و مسیر دانش‌آموزی را فعال نمی‌کند."
                  : "This is an internal read-only surface. It exposes curriculum state without mutating curriculum artifacts or enabling learner runtime."}
              </p>
            </div>

            <span className={styles.statusPlanned}>
              {fa ? "بازبینی انسانی در انتظار" : "Human review pending"}
            </span>
          </div>

          <div className={curriculumStyles.bookGrid}>
            <article className={curriculumStyles.bookCard}>
              <div className={curriculumStyles.bookTop}>
                <span className={curriculumStyles.pdfBadge}>
                  {fa ? "GRAPH" : "GRAPH"}
                </span>

                <span className={curriculumStyles.bookCode}>
                  {fa ? "ریاضی پایه اول" : preview.grade}
                </span>
              </div>

              <h3>
                {fa
                  ? preview.learningGraph.titleFa
                  : preview.learningGraph.titleEn}
              </h3>

              <p>
                {fa
                  ? "گراف یادگیری پایه اول به‌صورت Draft و Source-aligned نگهداری می‌شود و تا پایان بازبینی انسانی وارد Runtime فعال نمی‌شود."
                  : "The Grade 1 learning graph remains draft/source-aligned and cannot enter active runtime before qualified human review."}
              </p>

              <div className={styles.gradeRow}>
                {preview.learningGraph.skills.map((skill) => (
                  <span className={styles.gradeChip} key={skill.id}>
                    {fa ? skill.titleFa : skill.titleEn}
                  </span>
                ))}
              </div>

              <div className={curriculumStyles.bookActions}>
                <span className={curriculumStyles.pdfPending}>
                  {fa
                    ? preview.learningGraph.statusFa
                    : preview.learningGraph.statusEn}
                </span>
              </div>
            </article>

            <article className={curriculumStyles.bookCard}>
              <div className={curriculumStyles.bookTop}>
                <span className={curriculumStyles.pdfBadge}>
                  {fa ? "DIAG" : "DIAG"}
                </span>

                <span className={curriculumStyles.bookCode}>
                  {fa ? "ارزیابی تشخیصی" : "Diagnostic"}
                </span>
              </div>

              <h3>
                {fa
                  ? preview.diagnostic.titleFa
                  : preview.diagnostic.titleEn}
              </h3>

              <p>
                {fa
                  ? "آیتم‌های تشخیصی به Skillهای معتبر و Misconceptionهای تعریف‌شده متصل می‌شوند و ارزیابی آن‌ها تا حد ممکن قطعی و قابل ممیزی است."
                  : "Diagnostic items map to valid skills and misconception records, with deterministic and auditable evaluation wherever possible."}
              </p>

              <dl className={curriculumStyles.bookMeta}>
                <div>
                  <dt>{fa ? "نوع" : "Type"}</dt>
                  <dd>{fa ? "تشخیصی" : "Diagnostic"}</dd>
                </div>

                <div>
                  <dt>{fa ? "وضعیت" : "Status"}</dt>
                  <dd>
                    {fa
                      ? preview.diagnostic.statusFa
                      : preview.diagnostic.statusEn}
                  </dd>
                </div>

                <div>
                  <dt>{fa ? "نمونه نمایشی" : "Preview sample"}</dt>
                  <dd>
                    {fa
                      ? toPersianDigits(preview.diagnostic.items)
                      : preview.diagnostic.items}
                  </dd>
                </div>

                <div>
                  <dt>{fa ? "فعال برای دانش‌آموز" : "Learner active"}</dt>
                  <dd>{fa ? "خیر" : "No"}</dd>
                </div>
              </dl>

              <div className={curriculumStyles.bookActions}>
                <span className={curriculumStyles.pdfPending}>
                  {fa ? "فقط پیش‌نمایش داخلی" : "Internal preview only"}
                </span>
              </div>
            </article>

            <article className={curriculumStyles.bookCard}>
              <div className={curriculumStyles.bookTop}>
                <span className={curriculumStyles.pdfBadge}>
                  {fa ? "PRACTICE" : "PRACTICE"}
                </span>

                <span className={curriculumStyles.bookCode}>
                  {fa ? "تمرین" : "Practice"}
                </span>
              </div>

              <h3>
                {fa ? preview.practice.titleFa : preview.practice.titleEn}
              </h3>

              <p>
                {fa
                  ? "تمرین‌ها دارای Skill Mapping، سطح دشواری، Expected Evidence و قرارداد ارزیابی هستند؛ اما هنوز به تجربهٔ واقعی دانش‌آموز متصل نشده‌اند."
                  : "Practice items carry skill mapping, difficulty metadata, expected evidence and evaluation contracts, while remaining disconnected from real learner runtime."}
              </p>

              <div className={curriculumStyles.bookActions}>
                <span className={curriculumStyles.pdfPending}>
                  {fa
                    ? preview.practice.statusFa
                    : preview.practice.statusEn}
                </span>
              </div>
            </article>
          </div>

          <div className={styles.activeBook}>
            <strong>
              {fa ? "وضعیت Governance" : "Governance status"}
            </strong>

            <span>
              {fa
                ? preview.governance.reviewFa
                : preview.governance.reviewEn}
            </span>

            <span>
              {fa
                ? preview.governance.releaseFa
                : preview.governance.releaseEn}
            </span>
          </div>

          <p className={styles.notice}>
            {fa
              ? "این Preview هیچ Approval، Acceptance یا Activation ایجاد نمی‌کند. Release ریاضی پایه اول تا ثبت بازبینی واقعی آموزگار واجدصلاحیت مسدود باقی می‌ماند."
              : "This preview creates no approval, acceptance or activation. Grade 1 Mathematics remains release-blocked until genuine qualified-teacher review evidence exists."}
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
                        grade === activeCurriculum.grade
                          ? styles.gradeActive
                          : ""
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
                ? "ریاضی پایه اول اکنون دارای گراف و بانک محتوای Draft است، اما هنوز به‌دلیل الزام بازبینی انسانی در وضعیت فعال قرار ندارد."
                : "Grade 1 Mathematics now has draft graph and item-bank artifacts, but remains inactive because qualified human review is still required."}
            </span>
          </div>

          <p className={styles.notice}>
            {fa
              ? "توسعهٔ برنامهٔ درسی پایه‌به‌پایه انجام می‌شود. فعال‌سازی هر Curriculum فقط پس از عبور از منبع، گراف، آیتم، QA، بازبینی انسانی و Release Gate مجاز است."
              : "Curriculum expansion proceeds grade by grade. Activation is permitted only after source, graph, item-bank, QA, human-review and release gates have all passed."}
          </p>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}