"use client";

import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

const cycle = [
  ["۱. زمینهٔ یادگیری", "1. Learning context", "نقش، پایه، درس و هدف آموزشی مشخص می‌شود تا داده بدون زمینه تفسیر نشود.", "Role, grade, subject and learning objective establish context before evidence is interpreted."],
  ["۲. گراف برنامهٔ درسی", "2. Curriculum graph", "فصل‌ها، درس‌ها، مهارت‌ها و پیش‌نیازها به یک ساختار قابل محاسبه تبدیل می‌شوند.", "Chapters, lessons, skills and prerequisites become a computable structure."],
  ["۳. تشخیص", "3. Diagnosis", "پرسش‌های هدفمند تلاش می‌کنند نقطهٔ ضعف، پیش‌نیاز فراموش‌شده یا بدفهمی را پیدا کنند.", "Targeted questions look for gaps, forgotten prerequisites and likely misconceptions."],
  ["۴. ثبت شواهد", "4. Evidence capture", "پاسخ، تلاش، زمان و نتیجه به‌عنوان شواهد آموزشی ثبت می‌شوند؛ نه صرفاً یک نمرهٔ نهایی.", "Responses, attempts, timing and outcomes become learning evidence rather than only a final score."],
  ["۵. مدل دانش‌آموز", "5. Learner model", "وضعیت هر مهارت برای هر دانش‌آموز مستقل به‌روزرسانی می‌شود.", "Each learner keeps an independent, evolving state for each skill."],
  ["۶. انتخاب قدم بعدی", "6. Next-step selection", "سیستم از وضعیت فعلی، پیش‌نیازها و شواهد برای انتخاب تمرین، مرور یا پیشروی استفاده می‌کند.", "Current state, prerequisites and evidence inform whether to practice, review or progress."],
  ["۷. تمرین و راهنمایی", "7. Practice and guidance", "تمرین تطبیقی و راهنمای سقراطی برای ساخت فهم استفاده می‌شوند، نه فقط تولید پاسخ.", "Adaptive practice and Socratic guidance aim to build understanding, not merely output answers."],
  ["۸. بازخورد و حلقهٔ جدید", "8. Feedback and another loop", "شواهد جدید دوباره وارد مدل می‌شوند و مسیر می‌تواند تغییر کند؛ تطبیق یک تصمیم یک‌باره نیست.", "New evidence feeds back into the learner model; adaptation is an ongoing loop, not a one-time decision."],
  ["۹. نظارت معلم", "9. Teacher oversight", "معلم می‌تواند شواهد، وضعیت‌ها و موارد نیازمند بازبینی را ببیند و کنترل تصمیم‌های مهم را حفظ کند.", "Teachers can inspect evidence, learner states and review-worthy cases while retaining control over important decisions."],
] as const;

const layers = [
  ["برنامهٔ درسی", "Curriculum", "کتاب → فصل → درس → مهارت → پیش‌نیاز", "Book → chapter → lesson → skill → prerequisite"],
  ["شواهد", "Evidence", "پاسخ، تلاش، نتیجه، بازبینی", "Responses, attempts, outcomes, review"],
  ["مدل دانش‌آموز", "Learner model", "وضعیت مستقل هر مهارت", "Independent state per skill"],
  ["تطبیق", "Adaptation", "تمرین، مرور یا پیشروی بعدی", "Next practice, review or progression"],
  ["راهنمایی", "Guidance", "نشانه و سؤال سقراطی", "Hints and Socratic questions"],
  ["نظارت", "Oversight", "دید و کنترل معلم", "Teacher visibility and control"],
] as const;

export default function HowItWorksPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "فهمیو چطور کار می‌کند" : "How Fahmio works"}
            </span>
            <h1>
              {fa
                ? "از برنامهٔ درسی و تشخیص تا مدل دانش‌آموز، قدم بعدی و نظارت معلم."
                : "From curriculum and diagnosis to learner state, the next step and teacher oversight."}
            </h1>
            <p>
              {fa
                ? "Adaptive Learning فقط تغییر سختی سؤال نیست. یک چرخهٔ کامل نیاز دارد که بداند چه چیزی آموزش داده می‌شود، چه شواهدی از دانش‌آموز داریم، آن شواهد چه معنایی دارند و چه تصمیمی بعد از آن منطقی است."
                : "Adaptive learning is more than changing question difficulty. It requires a full loop connecting curriculum, learner evidence, interpretation and a sensible next action."}
            </p>
            <div className={styles.actionRow}>
              <a className={styles.primaryAction} href="/how-it-works/student">
                {fa ? "نسخهٔ دانش‌آموز" : "Student walkthrough"}
              </a>
              <a className={styles.secondaryAction} href="/how-it-works/teacher">
                {fa ? "نسخهٔ معلم" : "Teacher walkthrough"}
              </a>
            </div>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "فهمیو چه چیزی نیست؟" : "What Fahmio is not"}</strong>
            <p>
              {fa
                ? "فهمیو یک چت‌بات عمومی، موتور تولید جواب یا جایگزین معلم نیست. مدل زبانی فقط یکی از ابزارهای ممکن در لایهٔ راهنمایی است."
                : "Fahmio is not a generic chatbot, answer generator or teacher replacement. A language model is only one possible tool inside the guidance layer."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionHeader}>
            <h2>{fa ? "چرخهٔ تطبیق؛ قدم‌به‌قدم" : "The adaptation loop, step by step"}</h2>
            <p>
              {fa
                ? "هر بار که شواهد جدید ثبت می‌شود، سیستم می‌تواند وضعیت را دوباره ارزیابی کند."
                : "Each new piece of evidence can trigger another evaluation of learner state."}
            </p>
          </div>

          <div className={styles.capabilityGrid}>
            {cycle.map(([faTitle, enTitle, faText, enText]) => (
              <article className={styles.richCard} key={enTitle}>
                <h3>{fa ? faTitle : enTitle}</h3>
                <p>{fa ? faText : enText}</p>
              </article>
            ))}
          </div>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionHeader}>
            <h2>{fa ? "لایه‌های معماری یادگیری" : "Learning architecture layers"}</h2>
            <p>
              {fa
                ? "این لایه‌ها عمداً از هم جدا هستند تا منبع محتوا، شواهد، مدل دانش‌آموز و تصمیم الگوریتمی با هم مخلوط نشوند."
                : "These layers remain deliberately separated so curriculum source, evidence, learner state and algorithmic decisions do not collapse into one opaque system."}
            </p>
          </div>

          <div className={styles.layerStack}>
            {layers.map(([faTitle, enTitle, faText, enText], index) => (
              <article key={enTitle}>
                <span>{fa ? "۱۲۳۴۵۶"[index] : index + 1}</span>
                <div>
                  <strong>{fa ? faTitle : enTitle}</strong>
                  <p>{fa ? faText : enText}</p>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className={styles.section}>
          <div className={styles.threeColumnPanel}>
            <article className={styles.deepPanel}>
              <span className={styles.eyebrow}>{fa ? "دانش‌آموز" : "Student"}</span>
              <h3>{fa ? "می‌بیند الان کجاست و بعد چه می‌کند." : "Sees where they are and what comes next."}</h3>
              <a className={styles.textLink} href="/for-students">
                {fa ? "معرفی کامل برای دانش‌آموز ←" : "Full student overview →"}
              </a>
            </article>

            <article className={styles.deepPanel}>
              <span className={styles.eyebrow}>{fa ? "معلم" : "Teacher"}</span>
              <h3>{fa ? "شواهد را می‌بیند و کنترل تصمیم را حفظ می‌کند." : "Inspects evidence and keeps control of decisions."}</h3>
              <a className={styles.textLink} href="/for-teachers">
                {fa ? "معرفی کامل برای معلم ←" : "Full teacher overview →"}
              </a>
            </article>

            <article className={styles.deepPanel}>
              <span className={styles.eyebrow}>{fa ? "اعتماد" : "Trust"}</span>
              <h3>{fa ? "منبع، شواهد و محدودیت باید شفاف بمانند." : "Source, evidence and limitations should stay visible."}</h3>
              <a className={styles.textLink} href="/learning-trust">
                {fa ? "اصول اعتماد آموزشی ←" : "Learning trust principles →"}
              </a>
            </article>
          </div>
        </section>

        <section className={styles.section}>
          <div className={styles.callout}>
            <strong>{fa ? "وضعیت فعلی محصول" : "Current product state"}</strong>
            <p>
              {fa
                ? "ریاضی پایهٔ هشتم تنها دامنهٔ دارای محتوای واقعی واردشده است. پایه‌های ۱ تا ۱۲ در معماری محصول تعریف شده‌اند، اما PDFها و محتوای رسمی سایر دروس هنوز باید وارد و اعتبارسنجی شوند."
                : "Grade 8 Mathematics is the current domain with imported real content. Grades 1–12 exist in the product structure, but official PDFs and curriculum for other subjects still need to be imported and validated."}
            </p>
          </div>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
