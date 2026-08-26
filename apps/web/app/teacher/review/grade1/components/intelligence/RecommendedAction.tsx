import styles from "./RecommendedAction.module.css";


export type ActionType =
  | "practice"
  | "review"
  | "challenge";


type RecommendedActionProps = {
  action: ActionType;

  title: string;

  description: string;

  estimatedMinutes?: number;
};


const actionLabels: Record<ActionType, string> = {
  practice: "تمرین پیشنهادی",
  review: "مرور پیشنهادی",
  challenge: "فعالیت پیشرفته",
};


export default function RecommendedAction({
  action,
  title,
  description,
  estimatedMinutes,
}: RecommendedActionProps) {

  return (
    <section
      className={`${styles.card} ${styles[action]}`}
    >

      <header>
        <span>
          {actionLabels[action]}
        </span>
      </header>


      <h3>
        {title}
      </h3>


      <p>
        {description}
      </p>


      {estimatedMinutes && (
        <small>
          زمان پیشنهادی: {estimatedMinutes} دقیقه
        </small>
      )}

    </section>
  );
}