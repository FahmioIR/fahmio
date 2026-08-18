"use client";

import styles from "../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../product-foundation-ui";

const steps = [
  {
    faTitle: "انتخاب زمینهٔ واقعی یادگیری",
    enTitle: "Set the real learning context",
    faText: "نقش، پایه و درس مشخص می‌شوند تا داده‌ها بدون زمینه تفسیر نشوند.",
    enText: "Role, grade and subject establish context before evidence is interpreted.",
  },
  {
    faTitle: "ارزیابی تشخیصی",
    enTitle: "Diagnostic assessment",
    faText: "سؤال‌های هدفمند کمک می‌کنند شکاف مهارتی و نقطهٔ شروع واقعی دیده شود.",
    enText: "Targeted questions surface prerequisite gaps and a realistic starting point.",
  },
  {
    faTitle: "مدل وضعیت دانش‌آموز",
    enTitle: "Learner-state model",
    faText: "تسلط، تلاش‌ها، اطمینان و شواهد هر مهارت در یک وضعیت مستقل نگه‌داری می‌شوند.",
    enText: "Mastery, attempts, confidence and skill evidence form an independent learner state.",
  },
  {
    faTitle: "انتخاب قدم بعدی",
    enTitle: "Choose the next best step",
    faText: "به‌جای مسیر یکسان برای همه، قدم بعدی از وضعیت واقعی و پیش‌نیازها انتخاب می‌شود.",
    enText: "Instead of one fixed path, the next action follows current state and prerequisites.",
  },
  {
    faTitle: "تمرین و راهنمایی",
    enTitle: "Practice and guidance",
    faText: "تمرین تطبیقی و راهنمای سقراطی برای ساختن فهم استفاده می‌شوند، نه نمایش سریع پاسخ.",
    enText: "Adaptive practice and Socratic guidance build understanding rather than reveal answers immediately.",
  },
  {
    faTitle: "نظارت و تصمیم معلم",
    enTitle: "Teacher oversight",
    faText: "شواهد برای معلم قابل مشاهده می‌مانند و تصمیم‌های آموزشی پرریسک به انسان واگذار می‌شوند.",
    enText: "Evidence stays inspectable by teachers and high-stakes educational decisions remain human-led.",
  },
];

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
                ? "از «کجای مسیر هستی؟» تا «قدم بعدی چیست؟» با یک چرخهٔ قابل توضیح."
                : "From “where are you now?” to “what should happen next?” through an explainable loop."}
            </h1>
            <p>
              {fa
                ? "فهمیو یک چت‌بات آموزشی نیست. هستهٔ محصول ترکیبی از برنامهٔ درسی ساختاریافته، شواهد مهارتی، مدل وضعیت دانش‌آموز و نظارت معلم است."
                : "Fahmio is not an educational chatbot. Its core combines structured curriculum, skill evidence, learner-state modeling and teacher oversight."}
            </p>
          </div>

          <aside className={styles.heroPanel}>
            <strong>{fa ? "اصل محصول" : "Product principle"}</strong>
            <p>
              {fa
                ? "مدل زبانی می‌تواند به توضیح و گفت‌وگو کمک کند، اما جای برنامهٔ درسی، شواهد مهارتی یا تصمیم انسانی را نمی‌گیرد."
                : "A language model may support explanation and dialogue, but it does not replace curriculum, skill evidence or human judgment."}
            </p>
          </aside>
        </section>

        <section className={styles.section}>
          <div className={styles.stepsGrid}>
            {steps.map((step, index) => (
              <article className={styles.stepCard} key={step.enTitle}>
                <span className={styles.stepNumber}>
                  {fa ? "۰۱۲۳۴۵۶۷۸۹"[index + 1] : index + 1}
                </span>
                <h3>{fa ? step.faTitle : step.enTitle}</h3>
                <p>{fa ? step.faText : step.enText}</p>
              </article>
            ))}
          </div>

          <div className={styles.actionRow}>
            <a className={styles.primaryAction} href="/how-it-works/student">
              {fa ? "معرفی کامل برای دانش‌آموز" : "Full student walkthrough"}
            </a>
            <a className={styles.secondaryAction} href="/how-it-works/teacher">
              {fa ? "معرفی کامل برای معلم" : "Full teacher walkthrough"}
            </a>
          </div>
        </section>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
