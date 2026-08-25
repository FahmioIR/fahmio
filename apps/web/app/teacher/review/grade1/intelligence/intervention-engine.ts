import type { LearningSignalType } from "./learning-signals";


export type InterventionPriority =
  | "low"
  | "medium"
  | "high";


export type LearningIntervention = {
  skillId: string;

  action:
    | "practice"
    | "review"
    | "challenge";

  priority: InterventionPriority;

  reason: string;

  estimatedMinutes: number;
};


export function generateIntervention(
  skillId: string,
  signal: LearningSignalType,
): LearningIntervention {

  switch (signal) {

    case "risk":
      return {
        skillId,
        action: "review",
        priority: "high",
        reason:
          "دانش‌آموز نیاز به بازبینی پایه‌ای و مداخله آموزشی دارد.",
        estimatedMinutes: 15,
      };


    case "struggling":
      return {
        skillId,
        action: "practice",
        priority: "medium",
        reason:
          "تمرین هدفمند برای تثبیت مفهوم پیشنهاد می‌شود.",
        estimatedMinutes: 10,
      };


    case "mastered":
      return {
        skillId,
        action: "challenge",
        priority: "low",
        reason:
          "مهارت تثبیت شده و آماده فعالیت پیشرفته‌تر است.",
        estimatedMinutes: 10,
      };


    default:
      return {
        skillId,
        action: "practice",
        priority: "medium",
        reason:
          "داده کافی برای تصمیم قطعی وجود ندارد؛ تمرین پیشنهادی است.",
        estimatedMinutes: 10,
      };
  }
}