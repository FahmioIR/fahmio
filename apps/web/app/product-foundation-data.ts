export type ProductLanguage = "fa" | "en";

export type EducationStage = {
  id: string;
  titleFa: string;
  titleEn: string;
  descriptionFa: string;
  descriptionEn: string;
  grades: number[];
};

export const educationStages: EducationStage[] = [
  {
    id: "primary-cycle-1",
    titleFa: "ابتدایی دورهٔ اول",
    titleEn: "Primary — Cycle 1",
    descriptionFa: "پایه‌های اول تا سوم",
    descriptionEn: "Grades 1 to 3",
    grades: [1, 2, 3],
  },
  {
    id: "primary-cycle-2",
    titleFa: "ابتدایی دورهٔ دوم",
    titleEn: "Primary — Cycle 2",
    descriptionFa: "پایه‌های چهارم تا ششم",
    descriptionEn: "Grades 4 to 6",
    grades: [4, 5, 6],
  },
  {
    id: "lower-secondary",
    titleFa: "متوسطهٔ اول",
    titleEn: "Lower Secondary",
    descriptionFa: "پایه‌های هفتم تا نهم",
    descriptionEn: "Grades 7 to 9",
    grades: [7, 8, 9],
  },
  {
    id: "upper-secondary",
    titleFa: "متوسطهٔ دوم",
    titleEn: "Upper Secondary",
    descriptionFa: "پایه‌های دهم تا دوازدهم؛ رشته در لایهٔ بعدی انتخاب می‌شود",
    descriptionEn:
      "Grades 10 to 12; study track becomes a second-level selection",
    grades: [10, 11, 12],
  },
];

export const activeCurriculum = {
  grade: 8,
  subjectFa: "ریاضی",
  subjectEn: "Mathematics",
  bookFa: "ریاضی پایهٔ هشتم",
  bookEn: "Grade 8 Mathematics",
};

export function faDigits(value: string | number): string {
  return String(value).replace(/[0-9]/g, (digit) => "۰۱۲۳۴۵۶۷۸۹"[Number(digit)]);
}

export function gradeLabel(
  grade: number,
  language: ProductLanguage,
): string {
  return language === "fa" ? `پایهٔ ${faDigits(grade)}` : `Grade ${grade}`;
}

export function stageTitle(
  stage: EducationStage,
  language: ProductLanguage,
): string {
  return language === "fa" ? stage.titleFa : stage.titleEn;
}

export function stageDescription(
  stage: EducationStage,
  language: ProductLanguage,
): string {
  return language === "fa" ? stage.descriptionFa : stage.descriptionEn;
}
