"use client";

import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

export default function KnowledgePage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "پایگاه دانش فهمیو" : "Fahmio knowledge base"}
            </span>
            <h1>
              {fa
                ? "مفاهیم یادگیری تطبیقی را دقیق، شفاف و بدون شعار باز می‌کنیم."
                : "Clear, evidence-aware explanations of adaptive learning concepts."}
            </h1>
            <p>
              {fa
                ? "این بخش بلاگ و دانشنامهٔ فهمیو است؛ دربارهٔ معماری یادگیری تطبیقی، ارزیابی تشخیصی، مدل دانش‌آموز، نقش معلم، هوش مصنوعی آموزشی و طراحی قابل اعتماد."
                : "Fahmio's knowledge base covers adaptive-learning architecture, diagnostics, learner models, teacher roles, educational AI and trustworthy system design."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "سیاست محتوا" : "Editorial principle"}</strong>
            <p>
              {fa
                ? "مقاله‌های فنی و آموزشی باید بین شواهد پژوهشی، وضعیت واقعی محصول و دیدگاه طراحی فهمیو تفاوت روشن بگذارند."
                : "Technical and educational articles should distinguish research evidence, Fahmio's current product state and Fahmio's design perspective."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionHeader}>
            <h2>{fa ? "مقاله‌های ویژه" : "Featured articles"}</h2>
          </div>

          <div className={styles.knowledgeGrid}>
            <article className={styles.articleCard}>
              <span className={styles.articleBadge}>
                {fa ? "راهنمای جامع" : "Complete guide"}
              </span>
              <h2>
                {fa ? "سیستم یادگیری تطبیقی چیست؟" : "What is an adaptive learning system?"}
              </h2>
              <p>
                {fa
                  ? "از تعریف و اجزای معماری تا چرخهٔ تطبیق، نقش داده، تفاوت با شخصی‌سازی ساده، جایگاه معلم، محدودیت‌ها و رویکرد فهمیو."
                  : "Definition, architecture, adaptation loop, learner data, teacher role, limitations and Fahmio's approach."}
              </p>
              <div className={styles.articleMeta}>
                <span>{fa ? "زمان مطالعه: حدود ۱۵ دقیقه" : "About 15 min read"}</span>
                <span>{fa ? "به‌روزرسانی: ۲۷ مرداد ۱۴۰۵" : "Updated: 18 Aug 2026"}</span>
              </div>
              <a className={styles.primaryAction} href="/knowledge/adaptive-learning-system">
                {fa ? "خواندن مقاله" : "Read article"}
              </a>
            </article>

            <article className={styles.articleCardMuted}>
              <span className={styles.articleBadge}>
                {fa ? "در صف انتشار" : "Coming next"}
              </span>
              <h2>
                {fa
                  ? "ارزیابی تشخیصی دقیقاً چه چیزی را اندازه می‌گیرد؟"
                  : "What does diagnostic assessment actually measure?"}
              </h2>
              <p>
                {fa
                  ? "تفاوت نمره، مهارت، بدفهمی و پیش‌نیاز؛ و اینکه چرا یک آزمون کوتاه می‌تواند طراحی خوب یا بد داشته باشد."
                  : "The difference between score, skill, misconception and prerequisite evidence."}
              </p>
            </article>

            <article className={styles.articleCardMuted}>
              <span className={styles.articleBadge}>
                {fa ? "در صف انتشار" : "Coming next"}
              </span>
              <h2>{fa ? "مدل دانش‌آموز چیست؟" : "What is a learner model?"}</h2>
              <p>
                {fa
                  ? "چطور سیستم از پاسخ‌ها و تلاش‌ها یک وضعیت قابل استفاده برای تصمیم قدم بعدی می‌سازد."
                  : "How responses and attempts become a usable learner state for next-step decisions."}
              </p>
            </article>
          </div>
        </section>
      </div>

      <section className={styles.section} aria-labelledby="related-guides-heading">
        <div className={styles.sectionHeader}>
          <h2 id="related-guides-heading">{fa ? "مسیرهای پیشنهادی برای ادامه" : "Suggested paths to continue"}</h2>
          <p>{fa ? "برای فهم دقیق‌تر مفاهیم، مسیرهای مرتبط فهمیو را از همین صفحه ادامه دهید." : "Continue through Fahmio’s related guides for deeper context and clearer terminology."}</p>
        </div>
        <div className={styles.actionRow}>
          <a className={styles.secondaryAction} href="/capabilities">{fa ? "قابلیت‌های یادگیری تطبیقی فهمیو" : "Fahmio adaptive-learning capabilities"}</a>
          <a className={styles.secondaryAction} href="/for-students">{fa ? "یادگیری شخصی‌سازی‌شده برای دانش‌آموز" : "Personalized learning for students"}</a>
          <a className={styles.secondaryAction} href="/for-teachers">{fa ? "هوشمندی آموزشی برای معلم" : "Learning intelligence for teachers"}</a>
          <a className={styles.secondaryAction} href="/learning-trust">{fa ? "اعتماد و نظارت انسانی در هوش مصنوعی آموزشی" : "Trust and human oversight in educational AI"}</a>
        </div>
      </section>

      <ProductFooter language={language} />
    </main>
  );
}
