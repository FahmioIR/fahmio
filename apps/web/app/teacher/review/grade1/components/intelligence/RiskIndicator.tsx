import styles from "./RiskIndicator.module.css";


export type RiskLevel =
  | "low"
  | "medium"
  | "high";


type RiskIndicatorProps = {
  level: RiskLevel;

  label?: string;

  description?: string;
};


const labels: Record<RiskLevel, string> = {
  low: "پایدار",
  medium: "نیازمند توجه",
  high: "نیاز به مداخله",
};


export default function RiskIndicator({
  level,
  label,
  description,
}: RiskIndicatorProps) {

  return (
    <div
      className={`${styles.container} ${styles[level]}`}
    >

      <div className={styles.icon}>
        {level === "high"
          ? "🔴"
          : level === "medium"
            ? "🟡"
            : "🟢"}
      </div>


      <div>

        <strong>
          {label ?? labels[level]}
        </strong>


        {description && (
          <p>
            {description}
          </p>
        )}

      </div>

    </div>
  );
}