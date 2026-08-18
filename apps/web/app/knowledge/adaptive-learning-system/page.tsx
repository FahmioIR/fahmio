"use client";

import styles from "../../product-foundation.module.css";
import {
  ProductFooter,
  ProductHeader,
  useProductLanguage,
} from "../../product-foundation-ui";

const faToc = [
  ["تعریف", "definition"],
  ["مسئله‌ای که حل می‌کند", "problem"],
  ["اجزای اصلی", "components"],
  ["چرخهٔ تطبیق", "loop"],
  ["چه داده‌ای استفاده می‌شود؟", "signals"],
  ["تفاوت با شخصی‌سازی و چت‌بات", "difference"],
  ["نقش معلم", "teacher"],
  ["مزایا و محدودیت‌ها", "benefits"],
  ["اعتماد، حریم خصوصی و انصاف", "trust"],
  ["رویکرد فهمیو", "fahmio"],
  ["پرسش‌های متداول", "faq"],
  ["منابع", "sources"],
] as const;

const enToc = [
  ["Definition", "definition"],
  ["The problem it solves", "problem"],
  ["Core components", "components"],
  ["The adaptation loop", "loop"],
  ["What data is used?", "signals"],
  ["Adaptive vs personalized vs chatbot", "difference"],
  ["Teacher role", "teacher"],
  ["Benefits and limitations", "benefits"],
  ["Trust, privacy and equity", "trust"],
  ["Fahmio's approach", "fahmio"],
  ["FAQ", "faq"],
  ["Sources", "sources"],
] as const;

export default function AdaptiveLearningSystemArticle() {
  const { language, setLanguage } = useProductLanguage();
  const fa = language === "fa";
  const toc = fa ? faToc : enToc;

  return (
    <main className={styles.page} dir={fa ? "rtl" : "ltr"}>
      <ProductHeader language={language} setLanguage={setLanguage} />

      <div className={styles.shell}>
        <section className={styles.articleHero}>
          <span className={styles.eyebrow}>
            {fa ? "پایگاه دانش • راهنمای جامع" : "Knowledge base • Complete guide"}
          </span>
          <h1>
            {fa ? "سیستم یادگیری تطبیقی چیست؟" : "What is an adaptive learning system?"}
          </h1>
          <p>
            {fa
              ? "راهنمایی برای فهم معماری، داده، ارزیابی، مدل دانش‌آموز، موتور تطبیق، نقش معلم و مرزهای هوش مصنوعی در Adaptive Learning."
              : "A guide to architecture, learner evidence, assessment, learner models, adaptation, teacher oversight and AI boundaries in adaptive learning."}
          </p>
          <div className={styles.articleMeta}>
            <span>{fa ? "زمان مطالعه: حدود ۱۵ دقیقه" : "About 15 min read"}</span>
            <span>{fa ? "آخرین به‌روزرسانی: ۲۷ مرداد ۱۴۰۵" : "Last updated: 18 Aug 2026"}</span>
          </div>
        </section>

        <div className={styles.articleLayout}>
          <aside className={styles.articleToc}>
            <strong>{fa ? "فهرست مقاله" : "On this page"}</strong>
            <nav>
              {toc.map(([label, id]) => (
                <a href={`#${id}`} key={id}>
                  {label}
                </a>
              ))}
            </nav>
          </aside>

          <article className={styles.articleBody}>
            <section id="definition">
              <h2>
                {fa
                  ? "تعریف: سیستم یادگیری تطبیقی چیست؟"
                  : "Definition: what is an adaptive learning system?"}
              </h2>
              <p>
                {fa
                  ? "سیستم یادگیری تطبیقی یک محیط آموزشی است که مسیر، محتوا، سطح پشتیبانی یا ترتیب فعالیت‌ها را بر اساس شواهدی که از وضعیت فعلی دانش‌آموز دارد تغییر می‌دهد. تفاوت اصلی با یک دورهٔ ثابت این است که همهٔ دانش‌آموزان الزاماً یک ترتیب یکسان را طی نمی‌کنند."
                  : "An adaptive learning system changes learning path, content, support or activity sequence based on evidence about the learner's current state. Unlike a fixed course, learners do not necessarily follow the same sequence."}
              </p>
              <p>
                {fa
                  ? "در تعریف خوب Adaptive Learning، «تطبیق» باید به یک تصمیم آموزشی مشخص منتهی شود: مثلاً مرور یک پیش‌نیاز، ارائهٔ تمرین ساده‌تر یا دشوارتر، تغییر نوع راهنمایی، یا عبور به مهارت بعدی."
                  : "In a useful adaptive-learning definition, adaptation leads to a concrete instructional decision: review a prerequisite, change practice difficulty, adjust guidance, or move to the next skill."}
              </p>
              <div className={styles.callout}>
                <strong>{fa ? "نکتهٔ کلیدی" : "Key idea"}</strong>
                <p>
                  {fa
                    ? "Adaptive Learning فقط «پیشنهاد محتوا» نیست؛ باید بین شواهد دانش‌آموز و تصمیم آموزشی یک رابطهٔ مشخص وجود داشته باشد."
                    : "Adaptive learning is more than content recommendation; there should be a clear relationship between learner evidence and an instructional decision."}
                </p>
              </div>
            </section>

            <section id="problem">
              <h2>{fa ? "چه مسئله‌ای را حل می‌کند؟" : "What problem does it solve?"}</h2>
              <p>
                {fa
                  ? "کلاس و محتوای سنتی معمولاً یک ترتیب مشترک برای همه دارد، در حالی که دو دانش‌آموز با نمرهٔ مشابه می‌توانند مشکلات کاملاً متفاوتی داشته باشند. یکی ممکن است یک پیش‌نیاز را فراموش کرده باشد و دیگری مفهوم جدید را بد فهمیده باشد."
                  : "Traditional instruction often follows one common sequence even though two learners with similar scores may have very different needs. One may have a missing prerequisite while another holds a misconception about the current concept."}
              </p>
              <p>
                {fa
                  ? "هدف سیستم تطبیقی این نیست که برای هر دانش‌آموز یک دنیای کاملاً متفاوت بسازد؛ هدف این است که تفاوت‌های آموزشی مهم را تشخیص دهد و پاسخ مناسبی به آن‌ها بدهد."
                  : "The goal is not to create an entirely different universe for every learner. It is to detect educationally meaningful differences and respond appropriately."}
              </p>
            </section>

            <section id="components">
              <h2>
                {fa
                  ? "اجزای اصلی یک سیستم یادگیری تطبیقی"
                  : "Core components of an adaptive learning system"}
              </h2>
              <div className={styles.articleComponentGrid}>
                <div>
                  <strong>{fa ? "۱. مدل دامنه/برنامهٔ درسی" : "1. Domain or curriculum model"}</strong>
                  <p>
                    {fa
                      ? "مشخص می‌کند چه چیزی قرار است یاد گرفته شود: درس، مهارت، هدف، فصل و روابط پیش‌نیازی."
                      : "Defines what is being learned: subject, skills, objectives, chapters and prerequisite relationships."}
                  </p>
                </div>
                <div>
                  <strong>{fa ? "۲. مدل دانش‌آموز" : "2. Learner model"}</strong>
                  <p>
                    {fa
                      ? "تصویری به‌روزشونده از وضعیت مهارت‌ها، شواهد، تلاش‌ها و عدم‌قطعیت هر دانش‌آموز نگه می‌دارد."
                      : "Maintains an evolving view of skills, evidence, attempts and uncertainty for each learner."}
                  </p>
                </div>
                <div>
                  <strong>{fa ? "۳. ارزیابی و شواهد" : "3. Assessment and evidence"}</strong>
                  <p>
                    {fa
                      ? "پاسخ‌ها و فعالیت‌ها را به دادهٔ آموزشی قابل استفاده برای به‌روزرسانی مدل تبدیل می‌کند."
                      : "Turns responses and activities into educational evidence that can update the learner model."}
                  </p>
                </div>
                <div>
                  <strong>{fa ? "۴. مدل یا موتور تطبیق" : "4. Adaptation model or engine"}</strong>
                  <p>
                    {fa
                      ? "قواعد یا مدل‌هایی دارد که از وضعیت فعلی به تصمیم قدم بعدی می‌رسند."
                      : "Contains rules or models that map the current state to a next instructional action."}
                  </p>
                </div>
                <div>
                  <strong>{fa ? "۵. فضای محتوا و فعالیت" : "5. Content and activity space"}</strong>
                  <p>
                    {fa
                      ? "تمرین، توضیح، مثال، سؤال تشخیصی و راهنمایی‌هایی را در اختیار موتور تطبیق قرار می‌دهد."
                      : "Provides practice, explanations, examples, diagnostics and guidance for adaptation."}
                  </p>
                </div>
                <div>
                  <strong>{fa ? "۶. رابط و نقش معلم" : "6. Interface and teacher role"}</strong>
                  <p>
                    {fa
                      ? "تجربهٔ دانش‌آموز و ابزارهای مشاهده، بازبینی و کنترل برای معلم را فراهم می‌کند."
                      : "Provides the learner experience plus inspection, review and control tools for teachers."}
                  </p>
                </div>
              </div>
            </section>

            <section id="loop">
              <h2>{fa ? "چرخهٔ تطبیق چگونه کار می‌کند؟" : "How does the adaptation loop work?"}</h2>
              <ol className={styles.articleSteps}>
                <li>{fa ? "هدف یا مهارت آموزشی مشخص می‌شود." : "A learning target or skill is identified."}</li>
                <li>{fa ? "سیستم یک فعالیت یا سؤال متناسب ارائه می‌دهد." : "The system presents a suitable activity or question."}</li>
                <li>{fa ? "پاسخ و رفتار مرتبط به‌عنوان شواهد ثبت می‌شوند." : "Relevant response and behavior are captured as evidence."}</li>
                <li>{fa ? "مدل دانش‌آموز با شواهد جدید به‌روزرسانی می‌شود." : "The learner model is updated with new evidence."}</li>
                <li>{fa ? "پیش‌نیازها و گزینه‌های قدم بعدی بررسی می‌شوند." : "Prerequisites and candidate next actions are evaluated."}</li>
                <li>{fa ? "تمرین، مرور، راهنمایی یا پیشروی بعدی انتخاب می‌شود." : "Practice, review, guidance or progression is selected."}</li>
                <li>{fa ? "حلقه با شواهد جدید دوباره تکرار می‌شود." : "The loop repeats as new evidence arrives."}</li>
              </ol>
              <p>
                {fa
                  ? "بنابراین یک سیستم تطبیقی واقعی باید «حافظهٔ آموزشی» داشته باشد؛ اگر هر جلسه از صفر شروع شود، شخصی‌سازی پایدار شکل نمی‌گیرد."
                  : "A real adaptive system therefore needs educational memory. If every session starts from zero, durable personalization cannot emerge."}
              </p>
            </section>

            <section id="signals">
              <h2>
                {fa
                  ? "سیستم از چه داده‌ای برای تطبیق استفاده می‌کند؟"
                  : "What data can drive adaptation?"}
              </h2>
              <p>
                {fa
                  ? "رایج‌ترین سیگنال‌ها شامل درست/غلط بودن پاسخ، نوع خطا، تعداد تلاش، سابقهٔ مهارت، توالی فعالیت‌ها و گاهی زمان پاسخ هستند. اما استفاده از هر داده‌ای باید دلیل آموزشی داشته باشد."
                  : "Common signals include correctness, error type, number of attempts, skill history, activity sequence and sometimes response time. Every signal should have an educational rationale."}
              </p>
              <div className={styles.twoColumnPanel}>
                <div className={styles.deepPanel}>
                  <h3>{fa ? "سیگنال مفید" : "Useful signal"}</h3>
                  <p>
                    {fa
                      ? "پاسخ به سؤال مشخصی که مستقیماً یک مهارت یا پیش‌نیاز را می‌سنجد."
                      : "A response to a question that directly assesses a defined skill or prerequisite."}
                  </p>
                </div>
                <div className={styles.deepPanel}>
                  <h3>{fa ? "سیگنال نیازمند احتیاط" : "Signal requiring caution"}</h3>
                  <p>
                    {fa
                      ? "ویژگی‌هایی که رابطهٔ آموزشی روشن ندارند یا می‌توانند به سوگیری، برچسب‌زنی یا نقض حریم خصوصی منجر شوند."
                      : "Features without a clear instructional relationship, or those that could create bias, labeling or privacy risk."}
                  </p>
                </div>
              </div>
            </section>

            <section id="difference">
              <h2>
                {fa
                  ? "تفاوت Adaptive Learning با شخصی‌سازی ساده و چت‌بات چیست؟"
                  : "Adaptive learning vs personalization and chatbots"}
              </h2>
              <div className={styles.comparisonTable}>
                <div>
                  <strong>{fa ? "سیستم ثابت" : "Fixed learning"}</strong>
                  <span>{fa ? "همه تقریباً یک مسیر دارند." : "Most learners follow the same path."}</span>
                </div>
                <div>
                  <strong>{fa ? "شخصی‌سازی ساده" : "Simple personalization"}</strong>
                  <span>{fa ? "محتوا بر اساس علاقه یا انتخاب کاربر مرتب می‌شود." : "Content is tailored by preference or user choice."}</span>
                </div>
                <div>
                  <strong>{fa ? "یادگیری تطبیقی" : "Adaptive learning"}</strong>
                  <span>{fa ? "شواهد یادگیری وضعیت را تغییر می‌دهند و قدم بعدی را عوض می‌کنند." : "Learning evidence changes learner state and the next instructional action."}</span>
                </div>
                <div>
                  <strong>{fa ? "چت‌بات آموزشی" : "Educational chatbot"}</strong>
                  <span>{fa ? "می‌تواند گفت‌وگو و توضیح بدهد؛ اما بدون مدل مهارت و برنامهٔ درسی لزوماً Adaptive Learning نیست." : "Can explain and converse, but without curriculum and learner-state models it is not necessarily adaptive learning."}</span>
                </div>
              </div>
            </section>

            <section id="teacher">
              <h2>{fa ? "نقش معلم در یادگیری تطبیقی چیست؟" : "What is the teacher's role?"}</h2>
              <p>
                {fa
                  ? "طراحی خوب نباید معلم را از حلقه حذف کند. معلم می‌تواند اهداف آموزشی، زمینهٔ کلاس، کیفیت محتوا و معنی شواهد را بهتر از یک الگوریتم خام تفسیر کند. سیستم باید اطلاعات را سازمان دهد و موارد مهم را برجسته کند، نه اینکه اختیار آموزشی را پنهان کند."
                  : "Good design should not remove teachers from the loop. Teachers bring curriculum goals, classroom context and interpretation that a raw algorithm does not possess. The system should organize evidence and surface important cases rather than hide educational control."}
              </p>
            </section>

            <section id="benefits">
              <h2>{fa ? "مزایا و محدودیت‌ها" : "Benefits and limitations"}</h2>
              <div className={styles.twoColumnPanel}>
                <div className={styles.deepPanel}>
                  <h3>{fa ? "ظرفیت‌های بالقوه" : "Potential value"}</h3>
                  <ul className={styles.detailList}>
                    <li>{fa ? "تمرکز بیشتر روی شکاف مهارتی واقعی" : "More focus on actual skill gaps"}</li>
                    <li>{fa ? "بازخورد و تصمیم سریع‌تر برای قدم بعدی" : "Faster feedback and next-step decisions"}</li>
                    <li>{fa ? "کاهش تمرین تکراری برای مهارت‌های مسلط" : "Less repetitive practice on mastered skills"}</li>
                    <li>{fa ? "دید مهارتی دقیق‌تر برای معلم" : "More granular skill visibility for teachers"}</li>
                  </ul>
                </div>
                <div className={styles.deepPanel}>
                  <h3>{fa ? "محدودیت‌ها و ریسک‌ها" : "Limitations and risks"}</h3>
                  <ul className={styles.detailList}>
                    <li>{fa ? "مدل دانش‌آموز می‌تواند اشتباه یا بیش‌ازحد مطمئن باشد." : "Learner models can be wrong or overconfident."}</li>
                    <li>{fa ? "محتوای ضعیف با الگوریتم خوب هم ضعیف می‌ماند." : "Weak content remains weak even with a good algorithm."}</li>
                    <li>{fa ? "داده‌های بیشتر می‌توانند ریسک حریم خصوصی را بالا ببرند." : "More data can increase privacy risk."}</li>
                    <li>{fa ? "اعتماد بیش از حد به اتوماسیون می‌تواند نقش معلم را تضعیف کند." : "Over-reliance on automation can weaken teacher judgment."}</li>
                  </ul>
                </div>
              </div>
              <p>
                {fa
                  ? "پژوهش‌ها نتایج امیدوارکننده‌ای گزارش می‌کنند، اما اثر Adaptive Learning به طراحی، زمینه، محتوا، نوع ارزیابی و نحوهٔ استفادهٔ معلم وابسته است؛ بنابراین نباید آن را یک راه‌حل جادویی دانست."
                  : "Research reports promising outcomes, but impact depends on design, context, content, assessment and teacher use. Adaptive learning should not be treated as a magic solution."}
              </p>
            </section>

            <section id="trust">
              <h2>{fa ? "اعتماد، حریم خصوصی و انصاف" : "Trust, privacy and equity"}</h2>
              <p>
                {fa
                  ? "هرچه سیستم تصمیم‌های بیشتری را با دادهٔ دانش‌آموز تطبیق دهد، اهمیت حفاظت از داده، دسترسی منصفانه، توضیح‌پذیری و امکان بازبینی بالاتر می‌رود. داده باید برای هدف آموزشی مشخص جمع شود و دانش‌آموز نباید فقط بر اساس یک برچسب یا پیش‌بینی محدود شود."
                  : "As more decisions adapt to learner data, privacy, equitable access, explainability and review become more important. Data should serve a clear educational purpose, and learners should not be constrained by a single label or prediction."}
              </p>
              <a className={styles.textLink} href="/learning-trust">
                {fa ? "اصول اعتماد آموزشی فهمیو ←" : "Fahmio learning-trust principles →"}
              </a>
            </section>

            <section id="fahmio">
              <h2>
                {fa
                  ? "فهمیو Adaptive Learning را چگونه می‌بیند؟"
                  : "How Fahmio approaches adaptive learning"}
              </h2>
              <p>
                {fa
                  ? "در معماری فهمیو، برنامهٔ درسی و گراف مهارت منبع ساختار آموزشی‌اند؛ ارزیابی و تمرین شواهد تولید می‌کنند؛ مدل دانش‌آموز وضعیت را نگه می‌دارد؛ موتور تطبیق قدم بعدی را انتخاب می‌کند؛ و لایهٔ معلم برای مشاهده و بازبینی باقی می‌ماند."
                  : "In Fahmio, curriculum and the skill graph provide educational structure; assessment and practice generate evidence; the learner model maintains state; adaptation selects a next action; and the teacher layer remains available for inspection and review."}
              </p>
              <div className={styles.callout}>
                <strong>{fa ? "وضعیت واقعی فعلی" : "Current real scope"}</strong>
                <p>
                  {fa
                    ? "در حال حاضر محتوای واقعی واردشده روی ریاضی پایهٔ هشتم متمرکز است. ساختار پایه‌های ۱ تا ۱۲ آماده شده، اما محتوای رسمی سایر کتاب‌ها باید از PDFهای معتبر وارد، تفکیک و اعتبارسنجی شود."
                    : "The currently imported real curriculum is focused on Grade 8 Mathematics. Grades 1–12 exist structurally, while official content for other books still needs verified PDF ingestion and validation."}
                </p>
              </div>
            </section>

            <section id="faq">
              <h2>{fa ? "پرسش‌های متداول" : "Frequently asked questions"}</h2>
              <div className={styles.faqGrid}>
                <details>
                  <summary>{fa ? "آیا Adaptive Learning یعنی هوش مصنوعی؟" : "Does adaptive learning always mean AI?"}</summary>
                  <p>{fa ? "نه. تطبیق می‌تواند با قواعد ساده، مدل‌های آماری یا روش‌های یادگیری ماشین انجام شود. مهم رابطهٔ شفاف بین شواهد و تصمیم آموزشی است." : "No. Adaptation can use rules, statistical models or machine learning. What matters is a meaningful link between evidence and instructional decisions."}</p>
                </details>
                <details>
                  <summary>{fa ? "آیا چت‌بات می‌تواند جای سیستم تطبیقی را بگیرد؟" : "Can a chatbot replace an adaptive system?"}</summary>
                  <p>{fa ? "نه به‌تنهایی. گفت‌وگو می‌تواند بخشی از راهنمایی باشد، اما برنامهٔ درسی، مدل مهارت، شواهد و موتور تصمیم هنوز لازم‌اند." : "Not by itself. Dialogue can support guidance, but curriculum, skill state, evidence and an adaptation mechanism are still needed."}</p>
                </details>
                <details>
                  <summary>{fa ? "آیا سیستم باید همیشه قدم بعدی را خودش انتخاب کند؟" : "Should the system always choose the next step?"}</summary>
                  <p>{fa ? "خیر. بعضی تصمیم‌ها می‌توانند خودکار باشند و بعضی، به‌خصوص موارد پرریسک یا نامطمئن، باید برای معلم قابل بازبینی بمانند." : "No. Some decisions can be automated while uncertain or high-stakes cases should remain reviewable by teachers."}</p>
                </details>
                <details>
                  <summary>{fa ? "آیا دادهٔ بیشتر همیشه تطبیق را بهتر می‌کند؟" : "Does more data always improve adaptation?"}</summary>
                  <p>{fa ? "خیر. داده باید مرتبط، قابل توضیح و متناسب با هدف آموزشی باشد؛ جمع‌آوری بی‌هدف فقط پیچیدگی و ریسک حریم خصوصی را بالا می‌برد." : "No. Data should be relevant, explainable and tied to an educational purpose; indiscriminate collection adds complexity and privacy risk."}</p>
                </details>
              </div>
            </section>

            <section id="sources">
              <h2>{fa ? "منابع و مطالعهٔ بیشتر" : "Sources and further reading"}</h2>
              <p>
                {fa
                  ? "این مقاله ترکیبی از مرورهای پژوهشی و چارچوب طراحی فهمیو است. ادعاهای پژوهشی به منابع زیر متکی‌اند؛ بخش «رویکرد فهمیو» توضیح طراحی محصول خود فهمیو است."
                  : "This article combines research reviews with Fahmio's product-design perspective. Research claims rely on the sources below; the Fahmio section describes Fahmio's own design approach."}
              </p>
              <ol className={styles.sourceList}>
                <li>
                  <a href="https://www.sciencedirect.com/science/article/pii/S1041608025001578" target="_blank" rel="noreferrer">
                    Adaptive learning, instruction, and teaching in schools: systematic review (Learning and Individual Differences, 2025)
                  </a>
                </li>
                <li>
                  <a href="https://www.sciencedirect.com/science/article/abs/pii/S0360131524001982" target="_blank" rel="noreferrer">
                    Development and techniques in learner model in adaptive e-learning system: systematic review (Computers & Education, 2024)
                  </a>
                </li>
                <li>
                  <a href="https://link.springer.com/article/10.1007/s40692-023-00283-x" target="_blank" rel="noreferrer">
                    A systematic review in understanding stakeholders’ role in developing adaptive learning systems (Journal of Computers in Education, 2024)
                  </a>
                </li>
                <li>
                  <a href="https://www.sciencedirect.com/science/article/pii/S2666557323000356" target="_blank" rel="noreferrer">
                    A one stop shop? Perspectives on adaptive learning technologies in K-12 education (Computers and Education Open, 2023)
                  </a>
                </li>
                <li>
                  <a href="https://www.unesco.org/en/articles/ai-and-education-protecting-rights-learners" target="_blank" rel="noreferrer">
                    UNESCO — AI and education: protecting the rights of learners (2025)
                  </a>
                </li>
              </ol>
            </section>
          </article>
        </div>
      </div>

      <ProductFooter language={language} />
    </main>
  );
}
