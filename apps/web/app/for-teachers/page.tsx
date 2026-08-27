"use client";

import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

const teacherUses = [
  {
    fa: "مشاهدهٔ وضعیت مهارتی",
    en: "Inspect skill state",
    faText: "به‌جای تکیه به یک نمرهٔ کل، وضعیت مهارت‌ها و پیش‌نیازهای مهم بررسی می‌شود.",
    enText: "Move beyond one aggregate score and inspect important skills and prerequisites.",
  },
  {
    fa: "اولویت‌بندی بازبینی",
    en: "Prioritize review",
    faText: "مواردی که شواهد ناکافی، تعارض یا نیاز به مداخله دارند برای بازبینی انسانی برجسته می‌شوند.",
    enText: "Cases with weak, conflicting or intervention-worthy evidence can be surfaced for human review.",
  },
  {
    fa: "ردیابی دلیل",
    en: "Trace the rationale",
    faText: "پیشنهاد بعدی باید به مهارت، شواهد و وضعیت دانش‌آموز متصل باشد.",
    enText: "A recommendation should connect back to the skill, evidence and learner state.",
  },
  {
    fa: "حفظ اختیار معلم",
    en: "Keep teacher control",
    faText: "سیستم پیشنهاد و سازمان‌دهی می‌کند؛ تصمیم آموزشی مهم در اختیار انسان باقی می‌ماند.",
    enText: "The system can recommend and organize while important educational decisions remain human-led.",
  },
];

export default function ForTeachersPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "فهمیو برای معلم" : "Fahmio for teachers"}
            </span>
            <h1>
              {fa
                ? "فهمیو باید به معلم دید بهتر بدهد؛ نه اینکه جای معلم تصمیم بگیرد."
                : "Fahmio should give teachers better visibility, not replace teacher judgment."}
            </h1>
            <p>
              {fa
                ? "هدف لایهٔ معلم تبدیل پاسخ‌ها و تلاش‌های پراکنده به شواهد مهارتی قابل بررسی، اولویت‌های روشن و تصمیم‌های توضیح‌پذیر است."
                : "The teacher layer turns scattered responses and attempts into inspectable skill evidence, clearer priorities and explainable decisions."}
            </p>
            <div className={styles.actionRow}>
              <a className={styles.primaryAction} href="/teacher">
                {fa ? "ورود به مسیر معلم" : "Open teacher path"}
              </a>
              <a className={styles.secondaryAction} href="/how-it-works/teacher">
                {fa ? "دیدن معماری معلم" : "See teacher architecture"}
              </a>
            </div>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "اصل کنترل انسانی" : "Human-control principle"}</strong>
            <p>
              {fa
                ? "پیشنهاد الگوریتمی باید قابل بررسی باشد و برای تصمیم‌های مهم، معلم بتواند دلیل، شواهد و منبع را ببیند."
                : "Algorithmic recommendations should be reviewable, with important decisions exposing rationale, evidence and source context to the teacher."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.capabilityGrid}>
            {teacherUses.map((item, index) => (
              <article className={styles.richCard} key={item.en}>
                <span className={styles.stepNumber}>
                  {fa ? "۱۲۳۴"[index] : index + 1}
                </span>
                <h3>{fa ? item.fa : item.en}</h3>
                <p>{fa ? item.faText : item.enText}</p>
              </article>
            ))}
          </div>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionHeader}>
            <h2>{fa ? "فضای کاری معلم چه خواهد داشت؟" : "What belongs in the teacher workspace?"}</h2>
          </div>

          <div className={styles.twoColumnPanel}>
            <article className={styles.deepPanel}>
              <h3>{fa ? "نمای کلاس و دانش‌آموز" : "Class and learner view"}</h3>
              <ul className={styles.detailList}>
                <li>{fa ? "پایه، درس و کلاس‌های تحت آموزش" : "Grades, subjects and classrooms"}</li>
                <li>{fa ? "مهارت‌های مسلط، نیازمند مرور و نامطمئن" : "Mastered, review-needed and uncertain skills"}</li>
                <li>{fa ? "دانش‌آموزهای نیازمند توجه" : "Learners needing attention"}</li>
              </ul>
            </article>

            <article className={styles.deepPanel}>
              <h3>{fa ? "بازبینی و ممیزی" : "Review and audit"}</h3>
              <ul className={styles.detailList}>
                <li>{fa ? "شواهد پاسخ و تلاش" : "Response and attempt evidence"}</li>
                <li>{fa ? "منبع محتوای آموزشی" : "Instructional source provenance"}</li>
                <li>{fa ? "دلیل پیشنهاد قدم بعدی" : "Rationale behind the next-step recommendation"}</li>
              </ul>
            </article>
          </div>

          <p className={styles.notice}>
            {fa
              ? "Teacher Review فعلی یک محیط تخصصی برای بررسی شواهد است. حساب واقعی معلم، کلاس و roster در فاز Auth + Teacher Workspace متصل می‌شوند."
              : "The existing Teacher Review is a specialist evidence environment. Real teacher identity, classrooms and rosters will be connected in the Auth + Teacher Workspace phase."}
          </p>
        </section>
      </div>

      <section className={styles.section} aria-labelledby="related-guides-heading">
        <div className={styles.sectionHeader}>
          <h2 id="related-guides-heading">{fa ? "مطالعهٔ مرتبط برای معلم" : "Related reading for teachers"}</h2>
          <p>{fa ? "برای فهم دقیق‌تر مفاهیم، مسیرهای مرتبط فهمیو را از همین صفحه ادامه دهید." : "Continue through Fahmio’s related guides for deeper context and clearer terminology."}</p>
        </div>
        <div className={styles.actionRow}>
          <a className={styles.secondaryAction} href="/knowledge/adaptive-learning-system">{fa ? "راهنمای سیستم یادگیری تطبیقی" : "Adaptive learning system guide"}</a>
          <a className={styles.secondaryAction} href="/learning-trust">{fa ? "اعتماد، شواهد و نظارت انسانی" : "Trust, evidence and human oversight"}</a>
          <a className={styles.secondaryAction} href="/curriculum">{fa ? "برنامهٔ درسی و گراف مهارت" : "Curriculum and skill graph"}</a>
        </div>
      </section>

      <ProductFooter language={language} />
    </main>
  );
}
