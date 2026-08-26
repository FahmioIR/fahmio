import styles from "./InsightCard.module.css";


export type InsightSeverity =
  | "stable"
  | "attention"
  | "critical";


export type InsightCardProps = {
  studentName: string;

  skillName: string;

  severity: InsightSeverity;

  summary: string;

  signals: string[];

  recommendation: string;
};


const severityLabel: Record<
  InsightSeverity,
  string
> = {
  stable: "وضعیت پایدار",
  attention: "نیاز به توجه",
  critical: "نیاز به مداخله",
};


export default function InsightCard({
  studentName,
  skillName,
  severity,
  summary,
  signals,
  recommendation,
}: InsightCardProps) {

  return (
    <section
      className={`${styles.card} ${styles[severity]}`}
      aria-label="AI learning insight"
    >

      <header className={styles.header}>

        <div>
          <h3>
            {studentName}
          </h3>

          <p>
            {skillName}
          </p>
        </div>


        <span className={styles.badge}>
          {severityLabel[severity]}
        </span>

      </header>


      <div className={styles.section}>

        <h4>
          تحلیل Fahmio
        </h4>

        <p>
          {summary}
        </p>

      </div>


      <div className={styles.section}>

        <h4>
          سیگنال‌های یادگیری
        </h4>

        <ul>

          {signals.map((signal) => (
            <li key={signal}>
              {signal}
            </li>
          ))}

        </ul>

      </div>


      <div className={styles.recommendation}>

        <h4>
          پیشنهاد آموزشی
        </h4>

        <p>
          {recommendation}
        </p>

      </div>


    </section>
  );
}