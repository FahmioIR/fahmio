import type { LearningSignal } from "./learning-signals";
import { generateIntervention } from "./intervention-engine";


export type TeacherRecommendation = {
  studentId: string;

  skillId: string;

  title: string;

  intervention: ReturnType<
    typeof generateIntervention
  >;

  teacherActions: (
    | "approve"
    | "modify"
    | "dismiss"
  )[];
};


export function createTeacherRecommendation(
  signal: LearningSignal,
): TeacherRecommendation {

  const intervention =
    generateIntervention(
      signal.skillId,
      signal.type,
    );


  return {
    studentId: signal.studentId,

    skillId: signal.skillId,

    title:
      signal.type === "risk"
        ? "نیاز به مداخله فوری آموزشی"
        : signal.type === "struggling"
          ? "تمرین هدفمند پیشنهاد می‌شود"
          : signal.type === "mastered"
            ? "فعالیت پیشرفته پیشنهاد می‌شود"
            : "تمرین تکمیلی پیشنهاد می‌شود",

    intervention,

    teacherActions: [
      "approve",
      "modify",
      "dismiss",
    ],
  };
}