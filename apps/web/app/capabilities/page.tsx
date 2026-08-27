"use client";

import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

const capabilities = [
  {
    key: "curriculum",
    faTitle: "گراف برنامهٔ درسی",
    enTitle: "Curriculum graph",
    faText:
      "کتاب، فصل، درس، مهارت و روابط پیش‌نیازی به ساختاری قابل محاسبه تبدیل می‌شوند تا سیستم بداند هر سؤال و فعالیت دقیقاً به کدام هدف آموزشی متصل است.",
    enText:
      "Books, chapters, lessons, skills and prerequisite relationships become a computable structure so every activity stays tied to a clear learning target.",
  },
  {
    key: "diagnostic",
    faTitle: "موتور تشخیصی",
    enTitle: "Diagnostic engine",
    faText:
      "هدف فقط گرفتن نمره نیست؛ پرسش تشخیصی باید کمک کند محل شکاف مهارتی، پیش‌نیاز ضعیف یا بدفهمی احتمالی روشن شود.",
    enText:
      "The goal is not merely a score. Diagnostic questions help locate skill gaps, weak prerequisites and likely misconceptions.",
  },
  {
    key: "learner",
    faTitle: "مدل وضعیت دانش‌آموز",
    enTitle: "Learner-state model",
    faText:
      "برای هر دانش‌آموز، شواهد تسلط، تلاش‌ها، پاسخ‌ها و تغییر وضعیت مهارت‌ها مستقل نگه‌داری می‌شوند تا مسیر یادگیری با فرد دیگری اشتباه نشود.",
    enText:
      "Mastery evidence, attempts, responses and skill-state changes are kept per learner so one learner's path is not confused with another's.",
  },
  {
    key: "adaptation",
    faTitle: "موتور تطبیق",
    enTitle: "Adaptation engine",
    faText:
      "قدم بعدی بر اساس وضعیت فعلی، پیش‌نیازها و شواهد انتخاب می‌شود؛ ممکن است برای یک دانش‌آموز مرور و برای دیگری پیشروی مناسب‌تر باشد.",
    enText:
      "The next action follows current state, prerequisites and evidence; one learner may need review while another is ready to progress.",
  },
  {
    key: "practice",
    faTitle: "تمرین تطبیقی",
    enTitle: "Adaptive practice",
    faText:
      "تمرین‌ها صرفاً تصادفی نمایش داده نمی‌شوند. سیستم تلاش می‌کند فعالیتی را انتخاب کند که برای مهارت و وضعیت فعلی معنا داشته باشد.",
    enText:
      "Practice is not intended to be random. Activities are selected to make sense for the current skill and learner state.",
  },
  {
    key: "tutor",
    faTitle: "راهنمای سقراطی",
    enTitle: "Socratic guidance",
    faText:
      "راهنمایی باید فهم را بسازد، نه اینکه جواب نهایی را فوری لو بدهد. سؤال، نشانه و سطح راهنمایی به فرایند یادگیری کمک می‌کنند.",
    enText:
      "Guidance should build understanding rather than immediately reveal the final answer. Questions, hints and scaffold levels support the learning process.",
  },
  {
    key: "teacher",
    faTitle: "هوشمندی برای معلم",
    enTitle: "Teacher intelligence",
    faText:
      "معلم باید بتواند شواهد، مهارت‌های نیازمند توجه و دلیل پیشنهادهای سیستم را ببیند و تصمیم آموزشی را در اختیار داشته باشد.",
    enText:
      "Teachers should be able to inspect evidence, attention-worthy skills and the rationale behind recommendations while retaining educational control.",
  },
  {
    key: "explain",
    faTitle: "توضیح‌پذیری",
    enTitle: "Explainability",
    faText:
      "هر پیشنهاد مهم باید تا حد امکان به مهارت، شواهد و منطق قابل ردیابی متصل باشد؛ «هوش مصنوعی گفت» برای فهمیو توضیح کافی نیست.",
    enText:
      "Important recommendations should be traceable to skills, evidence and understandable reasoning; “the AI said so” is not an adequate explanation.",
  },
];

export default function CapabilitiesPage() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />
      <div className={styles.shell}>
        <section className={styles.hero}>
          <div>
            <span className={styles.eyebrow}>
              {fa ? "قابلیت‌های فهمیو" : "Fahmio capabilities"}
            </span>
            <h1>
              {fa
                ? "زیرساخت یادگیری تطبیقی؛ از برنامهٔ درسی تا تصمیم قدم بعدی."
                : "Adaptive-learning infrastructure from curriculum structure to the next learning decision."}
            </h1>
            <p>
              {fa
                ? "فهمیو یک چت‌بات عمومی نیست. هر قابلیت در معماری محصول باید به برنامهٔ درسی، مهارت، شواهد یادگیری یا نظارت معلم متصل باشد."
                : "Fahmio is not a generic chatbot. Each capability is designed to connect back to curriculum, skills, learning evidence or teacher oversight."}
            </p>
          </div>
          <aside className={styles.heroPanel}>
            <strong>{fa ? "وضعیت فعلی" : "Current scope"}</strong>
            <p>
              {fa
                ? "زیرساخت اصلی برای ریاضی پایهٔ هشتم فعال است. توسعهٔ پایه‌ها و درس‌های دیگر باید با محتوای رسمی و اعتبارسنجی واقعی انجام شود."
                : "The current working curriculum scope is Grade 8 Mathematics. Expanding other grades and subjects requires official content and real validation."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.sectionHeader}>
            <h2>{fa ? "هسته‌های اصلی محصول" : "Core product capabilities"}</h2>
            <p>
              {fa
                ? "این قابلیت‌ها به‌صورت زنجیره‌ای کار می‌کنند؛ جدا کردن یکی از بقیه، تصویر ناقصی از Adaptive Learning می‌دهد."
                : "These capabilities work as a chain; looking at any single one in isolation gives an incomplete picture of adaptive learning."}
            </p>
          </div>

          <div className={styles.capabilityGrid}>
            {capabilities.map((item, index) => (
              <article className={styles.richCard} key={item.key}>
                <span className={styles.stepNumber}>
                  {fa ? "۱۲۳۴۵۶۷۸"[index] : index + 1}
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
              <span className={styles.eyebrow}>
                {fa ? "آنچه سیستم انجام می‌دهد" : "What the system does"}
              </span>
              <h2>
                {fa ? "شواهد را به قدم بعدی تبدیل می‌کند." : "Turns evidence into a next step."}
              </h2>
              <ul className={styles.detailList}>
                <li>{fa ? "مهارت هدف را مشخص می‌کند." : "Identifies the target skill."}</li>
                <li>{fa ? "پیش‌نیازها را بررسی می‌کند." : "Checks prerequisites."}</li>
                <li>{fa ? "شواهد پاسخ و تلاش را ثبت می‌کند." : "Records response and attempt evidence."}</li>
                <li>{fa ? "وضعیت مهارت را به‌روزرسانی می‌کند." : "Updates skill state."}</li>
                <li>{fa ? "قدم بعدی را پیشنهاد می‌دهد." : "Recommends a next action."}</li>
              </ul>
            </article>

            <article className={styles.deepPanel}>
              <span className={styles.eyebrow}>
                {fa ? "آنچه سیستم نباید انجام دهد" : "What the system should not do"}
              </span>
              <h2>
                {fa ? "جایگزین قضاوت آموزشی انسان نمی‌شود." : "It does not replace human educational judgment."}
              </h2>
              <ul className={styles.detailList}>
                <li>{fa ? "محتوای رسمی را حدس نمی‌زند." : "Does not invent official curriculum."}</li>
                <li>{fa ? "از یک نمره دربارهٔ کل دانش‌آموز نتیجه‌گیری نمی‌کند." : "Does not reduce a learner to one score."}</li>
                <li>{fa ? "پاسخ مدل زبانی را منبع حقیقت نمی‌گیرد." : "Does not treat an LLM response as the source of truth."}</li>
                <li>{fa ? "تصمیم‌های پرریسک را خودکار نهایی نمی‌کند." : "Does not autonomously finalize high-stakes decisions."}</li>
              </ul>
            </article>
          </div>
        </section>
      </div>
      <section className={styles.section} aria-labelledby="related-guides-heading">
        <div className={styles.sectionHeader}>
          <h2 id="related-guides-heading">{fa ? "برای درک عمیق‌تر معماری فهمیو" : "Explore Fahmio’s learning architecture"}</h2>
          <p>{fa ? "برای فهم دقیق‌تر مفاهیم، مسیرهای مرتبط فهمیو را از همین صفحه ادامه دهید." : "Continue through Fahmio’s related guides for deeper context and clearer terminology."}</p>
        </div>
        <div className={styles.actionRow}>
          <a className={styles.secondaryAction} href="/knowledge/adaptive-learning-system">{fa ? "سیستم یادگیری تطبیقی چیست؟" : "What is an adaptive learning system?"}</a>
          <a className={styles.secondaryAction} href="/curriculum">{fa ? "برنامهٔ درسی و منابع آموزشی" : "Curriculum and learning sources"}</a>
          <a className={styles.secondaryAction} href="/learning-trust">{fa ? "اعتماد آموزشی و هوش مصنوعی" : "Learning trust and AI"}</a>
        </div>
      </section>

      <ProductFooter language={language} />
    </main>
  );
}
