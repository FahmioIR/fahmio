import styles from "./page.module.css";

const architecture = [
  {
    step: "01",
    title: "Curriculum Graph",
    text: "ساختار رسمی درس را به فصل، درس و هدف‌های یادگیری قابل ردیابی تبدیل می‌کند.",
  },
  {
    step: "02",
    title: "Skill Graph",
    text: "مهارت‌ها و پیش‌نیازهای واقعی یادگیری را به یک گراف قابل محاسبه تبدیل می‌کند.",
  },
  {
    step: "03",
    title: "Diagnostic Engine",
    text: "با سؤال‌های تشخیصی مشخص می‌کند دانش‌آموز دقیقاً کجا مشکل دارد.",
  },
  {
    step: "04",
    title: "Student Model",
    text: "برای هر دانش‌آموز یک وضعیت یادگیری مستقل و قابل‌به‌روزرسانی نگه می‌دارد.",
  },
  {
    step: "05",
    title: "Adaptive Engine",
    text: "از روی وضعیت واقعی دانش‌آموز، قدم بعدی یادگیری را انتخاب می‌کند.",
  },
  {
    step: "06",
    title: "AI Tutor",
    text: "توضیح و تمرین را ارائه می‌کند، اما منبع حقیقت تصمیم آموزشی نیست.",
  },
  {
    step: "07",
    title: "Teacher Intelligence",
    text: "به معلم دید عملیاتی از مهارت‌ها، بدفهمی‌ها و مسیر بازبینی می‌دهد.",
  },
];

const productFacts = [
  { value: "۹۸", label: "مهارت مدل‌شده" },
  { value: "۹۸", label: "سؤال تشخیصی" },
  { value: "۳", label: "بسته بازبینی معلم" },
  { value: "۶", label: "فصل آماده نمایش" },
];

export default function LaunchShowcasePage() {
  return (
    <main className={styles.page} dir="rtl">
      <section className={styles.hero}>
        <div className={styles.heroGlow} aria-hidden="true" />
        <div className={styles.heroContent}>
          <div className={styles.badgeRow}>
            <span className={styles.badgePrimary}>
              AI Learning Twin · M1.7.2
            </span>
            <span className={styles.badgeSecondary}>
              نسخه نمایشی قابل اشتراک
            </span>
          </div>

          <p className={styles.eyebrow}>
            Personalized Learning Infrastructure
          </p>

          <h1>
            هر دانش‌آموز دقیقاً
            <br />
            <strong>بعد از این چه چیزی باید یاد بگیرد؟</strong>
          </h1>

          <p className={styles.lead}>
            AI Learning Twin یک زیرساخت یادگیری تطبیقی فارسی‌محور است که
            برنامه درسی، مهارت‌ها، تشخیص، مدل دانش‌آموز و تصمیم «قدم بعدی»
            را در یک جریان قابل ردیابی به هم متصل می‌کند.
          </p>

          <div className={styles.ctaRow}>
            <a className={styles.ctaPrimary} href="/">
              مشاهده تجربه دانش‌آموز
              <span aria-hidden="true">←</span>
            </a>

            <a className={styles.ctaSecondary} href="/teacher/review/">
              مشاهده دموی بازبینی معلم
              <span aria-hidden="true">←</span>
            </a>
          </div>

          <p className={styles.heroNote}>
            دموی معلم داده نمایشی دارد و هیچ Human Attestation یا پذیرش واقعی
            برنامه درسی ایجاد نمی‌کند.
          </p>
        </div>
      </section>

      <section className={styles.metrics} aria-label="وضعیت دموی محصول">
        {productFacts.map((fact) => (
          <article className={styles.metricCard} key={fact.label}>
            <strong>{fact.value}</strong>
            <span>{fact.label}</span>
          </article>
        ))}
      </section>

      <section className={styles.problemSection}>
        <div className={styles.sectionHeading}>
          <span>مسئله‌ای که محصول حل می‌کند</span>
          <h2>از «نمره چند شد؟» به «قدم بعدی چیست؟»</h2>
          <p>
            نمره به‌تنهایی نمی‌گوید دانش‌آموز کدام پیش‌نیاز را از دست داده،
            چه بدفهمی‌ای دارد و حالا باید دقیقاً روی چه چیزی کار کند.
          </p>
        </div>

        <div className={styles.problemGrid}>
          <article className={styles.problemCard}>
            <span className={styles.cardIndex}>A</span>
            <h3>تشخیص سطحی</h3>
            <p>
              آزمون سنتی نتیجه را نشان می‌دهد، اما معمولاً ساختار خطای
              دانش‌آموز را به مهارت و پیش‌نیاز وصل نمی‌کند.
            </p>
          </article>

          <article className={styles.problemCard}>
            <span className={styles.cardIndex}>B</span>
            <h3>مسیر یکسان برای همه</h3>
            <p>
              دو دانش‌آموز با نمره مشابه ممکن است به دو قدم بعدی کاملاً
              متفاوت نیاز داشته باشند.
            </p>
          </article>

          <article className={styles.problemCard}>
            <span className={styles.cardIndex}>C</span>
            <h3>هوش مصنوعی بدون قرارداد آموزشی</h3>
            <p>
              مدل زبانی می‌تواند توضیح بدهد، اما نباید بدون گراف مهارت و
              قرارداد پذیرش، منبع حقیقت آموزشی باشد.
            </p>
          </article>
        </div>
      </section>

      <section className={styles.demoSection}>
        <div className={styles.sectionHeading}>
          <span>دو مسیر قابل مشاهده همین حالا</span>
          <h2>محصول را از دو زاویه ببینید</h2>
        </div>

        <div className={styles.demoGrid}>
          <article className={styles.demoCard}>
            <div className={styles.demoCardTop}>
              <span className={styles.demoIcon}>01</span>
              <span className={styles.livePill}>LIVE DEMO</span>
            </div>

            <h3>تجربه دانش‌آموز</h3>
            <p>
              پاسخ به سؤال تشخیصی، تغییر وضعیت تسلط و پیشنهاد مهارت بعدی را
              در جریان اصلی یادگیری ببینید.
            </p>

            <ul>
              <li>وضعیت مستقل برای هر دانش‌آموز</li>
              <li>ثبت Attempt و بدفهمی</li>
              <li>Next Skill بر اساس پیش‌نیاز</li>
              <li>رابط فارسی و RTL</li>
            </ul>

            <a href="/">
              ورود به دموی دانش‌آموز
              <span aria-hidden="true">←</span>
            </a>
          </article>

          <article className={styles.demoCard}>
            <div className={styles.demoCardTop}>
              <span className={styles.demoIcon}>02</span>
              <span className={styles.safePill}>SYNTHETIC</span>
            </div>

            <h3>Teacher Review Intelligence</h3>
            <p>
              دموی کامل فصل ۱ را با تصمیم‌های نمونه، دلایل بازبینی و
              معیارهای توضیح‌دار ببینید.
            </p>

            <ul>
              <li>۲۰ مهارت + ۲۰ سؤال تشخیصی</li>
              <li>معیارهای بازشونده و قابل توضیح</li>
              <li>نمونه تأیید / اصلاح / رد</li>
              <li>Submit و Attestation واقعی غیرفعال</li>
            </ul>

            <a href="/teacher/review/">
              ورود به دموی معلم
              <span aria-hidden="true">←</span>
            </a>
          </article>
        </div>
      </section>

      <section className={styles.architectureSection}>
        <div className={styles.sectionHeading}>
          <span>هسته محصول</span>
          <h2>هفت لایه، یک تصمیم آموزشی</h2>
          <p>
            LLM قابل تعویض است؛ قرارداد مهارت، شواهد، پیش‌نیازها و وضعیت
            دانش‌آموز منبع حقیقت تصمیم هستند.
          </p>
        </div>

        <div className={styles.architectureGrid}>
          {architecture.map((item) => (
            <article className={styles.architectureCard} key={item.step}>
              <span>{item.step}</span>
              <h3>{item.title}</h3>
              <p>{item.text}</p>
            </article>
          ))}
        </div>
      </section>

      <section className={styles.trustSection}>
        <div>
          <span className={styles.trustBadge}>Source-aligned</span>
          <h2>دمو نمایشی است؛ قرارداد پذیرش واقعی نیست.</h2>
          <p>
            محتوای نمایشی برای ارزیابی تجربه محصول است. بازبینی واقعی فقط با
            تصمیم انسانی معلم واجدصلاحیت، Human Attestation و چرخه پذیرش
            مستقل وارد curriculum می‌شود.
          </p>
        </div>

        <div className={styles.trustStats}>
          <div>
            <strong>۰</strong>
            <span>پذیرش ساختگی</span>
          </div>
          <div>
            <strong>۱۰۰٪</strong>
            <span>تفکیک Demo / Human Review</span>
          </div>
        </div>
      </section>

      <footer className={styles.footer}>
        <div>
          <strong>AI Learning Twin</strong>
          <span>Product Showcase · M1.7.2</span>
        </div>

        <a href="/teacher/review/">
          شروع دموی فصل ۱
          <span aria-hidden="true">←</span>
        </a>
      </footer>
    </main>
  );
}
