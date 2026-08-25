import InsightCard from "../InsightCard";
import RiskIndicator from "../RiskIndicator";
import RecommendedAction from "../RecommendedAction";

import styles from "./TeacherIntelligencePanel.module.css";


export default function TeacherIntelligencePanel() {

  return (
    <section className={styles.panel}>

      <header className={styles.header}>

        <div>

          <h2>
            هوش یادگیری Fahmio
          </h2>

          <p>
            تحلیل سیگنال‌های یادگیری و پیشنهاد اقدام آموزشی
          </p>

        </div>

      </header>


      <div className={styles.content}>


        <InsightCard

          studentName="علی احمدی"

          skillName="جمع دو رقمی"

          severity="attention"

          summary="الگوی یادگیری نشان می‌دهد دانش‌آموز در تثبیت مفهوم نیاز به تمرین هدفمند دارد."

          signals={[
            "کاهش نرخ پاسخ صحیح در تمرین‌های اخیر",
            "نیاز به تکرار مفهوم پایه",
            "افزایش زمان حل مسئله",
          ]}

          recommendation="تمرین تطبیقی کوتاه و مرور مفهوم قبل از ورود به مرحله بعدی پیشنهاد می‌شود."

        />


        <RiskIndicator

          level="medium"

          description="سطح یادگیری نیازمند توجه معلم است."

        />


        <RecommendedAction

          action="practice"

          title="تمرین هدفمند ارزش مکانی"

          description="یک مسیر تمرینی کوتاه برای تثبیت مفهوم و افزایش اعتماد یادگیری."

          estimatedMinutes={10}

        />


      </div>


    </section>
  );
}