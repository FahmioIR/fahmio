"use client";

import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

const principles = [
  {
    faTitle: "منبع‌پذیری محتوا",
    enTitle: "Content provenance",
    faText: "کتاب، فصل، مهارت و محتوای آموزشی باید به منبع قابل ردیابی متصل باشند؛ محتوای رسمی نباید از روی حدس ساخته شود.",
    enText: "Books, chapters, skills and instructional content should remain traceable to a source; official curriculum must not be fabricated.",
  },
  {
    faTitle: "توضیح‌پذیری پیشنهاد",
    enTitle: "Explainable recommendations",
    faText: "پیشنهاد قدم بعدی باید تا حد امکان با مهارت، پیش‌نیاز و شواهد قابل توضیح باشد.",
    enText: "Next-step recommendations should be explainable through skills, prerequisites and learning evidence.",
  },
  {
    faTitle: "نظارت انسانی",
    enTitle: "Human oversight",
    faText: "هوش مصنوعی می‌تواند کمک کند، اما تصمیم‌های آموزشی پرریسک باید قابل بازبینی و تحت کنترل انسان باقی بمانند.",
    enText: "AI can assist, while high-stakes educational decisions remain reviewable and human-controlled.",
  },
  {
    faTitle: "کمینه‌سازی داده",
    enTitle: "Data minimization",
    faText: "برای تطبیق باید فقط داده‌ای جمع شود که هدف آموزشی مشخصی دارد؛ دادهٔ بیشتر همیشه به معنای یادگیری بهتر نیست.",
    enText: "Adaptation should rely on data with a clear educational purpose; more data does not automatically mean better learning.",
  },
  {
    faTitle: "مرزبندی مدل زبانی",
    enTitle: "Language-model boundaries",
    faText: "مدل زبانی ابزار توضیح و گفت‌وگو است، نه مرجع برنامهٔ درسی یا منبع حقیقت دربارهٔ وضعیت دانش‌آموز.",
    enText: "A language model is a tool for explanation and dialogue, not the curriculum authority or the source of truth about learner state.",
  },
  {
    faTitle: "شفافیت محدودیت‌ها",
    enTitle: "Transparent limitations",
    faText: "اگر یک قابلیت هنوز دمو، آزمایشی یا فاقد محتوای کامل است باید همان‌طور نمایش داده شود.",
    enText: "If a capability is still a demo, experimental or content-incomplete, that status should be stated clearly.",
  },
];

export default function LearningTrustPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />
      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "اعتماد آموزشی" : "Learning trust"}
            </span>
            <h1>
              {fa
                ? "یک سیستم آموزشی هوشمند فقط وقتی ارزش دارد که بتوان به داده، منبع و تصمیم آن اعتماد کرد."
                : "An intelligent learning system is valuable only when its data, sources and decisions can be trusted."}
            </h1>
            <p>
              {fa
                ? "در فهمیو، اعتماد آموزشی یعنی مرز بین برنامهٔ درسی، شواهد، الگوریتم، مدل زبانی و تصمیم انسانی روشن باشد."
                : "At Fahmio, learning trust means keeping clear boundaries between curriculum, evidence, algorithms, language models and human judgment."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "قانون ساده" : "A simple rule"}</strong>
            <p>
              {fa
                ? "اگر نتوانیم توضیح دهیم یک پیشنهاد از کدام مهارت و شواهد آمده، آن پیشنهاد برای تصمیم آموزشی مهم کافی نیست."
                : "If we cannot explain which skill and evidence produced a recommendation, it is not sufficient for an important educational decision."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.capabilityGrid}>
            {principles.map((item, index) => (
              <article className={styles.richCard} key={item.enTitle}>
                <span className={styles.stepNumber}>
                  {fa ? "۱۲۳۴۵۶"[index] : index + 1}
                </span>
                <h3>{fa ? item.faTitle : item.enTitle}</h3>
                <p>{fa ? item.faText : item.enText}</p>
              </article>
            ))}
          </div>
        </section>

        <section className={styles.section}>
          <div className={styles.twoColumnPanel}>
            <article className={styles.deepPanel}>
              <h2>{fa ? "وضعیت امروز فهمیو" : "Fahmio today"}</h2>
              <ul className={styles.detailList}>
                <li>{fa ? "ریاضی پایهٔ هشتم محتوای واقعی فعال دارد." : "Grade 8 Mathematics is the current real active curriculum."}</li>
                <li>{fa ? "ورود واقعی دانش‌آموز/معلم هنوز متصل نشده است." : "Real student/teacher authentication is not connected yet."}</li>
                <li>{fa ? "Teacher Review و Tutor دارای محدودیت‌های صریح هستند." : "Teacher Review and Tutor expose explicit limitations."}</li>
              </ul>
            </article>
            <article className={styles.deepPanel}>
              <h2>{fa ? "تعهد طراحی" : "Design commitment"}</h2>
              <ul className={styles.detailList}>
                <li>{fa ? "داده و منبع قبل از ظاهر تبلیغاتی." : "Evidence and provenance before marketing claims."}</li>
                <li>{fa ? "مسیر قابل ممیزی برای تصمیم‌های مهم." : "Auditable paths for important decisions."}</li>
                <li>{fa ? "نقش فعال معلم در بازبینی و کنترل." : "Active teacher involvement in review and control."}</li>
              </ul>
            </article>
          </div>
        </section>
      </div>
      <section className={styles.section} aria-labelledby="related-guides-heading">
        <div className={styles.sectionHeader}>
          <h2 id="related-guides-heading">{fa ? "راهنماهای مرتبط با هوش مصنوعی آموزشی" : "Related educational AI guides"}</h2>
          <p>{fa ? "برای فهم دقیق‌تر مفاهیم، مسیرهای مرتبط فهمیو را از همین صفحه ادامه دهید." : "Continue through Fahmio’s related guides for deeper context and clearer terminology."}</p>
        </div>
        <div className={styles.actionRow}>
          <a className={styles.secondaryAction} href="/knowledge/adaptive-learning-system">{fa ? "یادگیری تطبیقی؛ تعریف، معماری و محدودیت‌ها" : "Adaptive learning: definition, architecture and limits"}</a>
          <a className={styles.secondaryAction} href="/for-teachers">{fa ? "نقش معلم در فهمیو" : "The teacher’s role in Fahmio"}</a>
          <a className={styles.secondaryAction} href="/capabilities">{fa ? "قابلیت‌های سیستم یادگیری تطبیقی" : "Adaptive learning capabilities"}</a>
        </div>
      </section>

      <ProductFooter language={language} />
    </main>
  );
}
