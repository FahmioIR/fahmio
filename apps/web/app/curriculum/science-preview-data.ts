/*
 * C2.11 read-only projection of canonical Grade 1 Science artifacts.
 *
 * Canonical sources:
 * - data/curriculum/ir/science/g1/official-source.json
 * - data/curriculum/ir/science/g1/official-structure.json
 * - data/curriculum/ir/science/g1/learning-graph.json
 * - data/curriculum/ir/science/g1/assessment-items.json
 * - data/curriculum/ir/science/g1/release-readiness-evidence.json
 * - data/curriculum/runtime/ir-science-g1-lifecycle-gate.json
 *
 * This projection is presentation-only.
 * It contains no learner state and cannot mutate curriculum lifecycle state.
 */

export const sciencePreviewData = {
  curriculumId: "IR-SCIENCE-G1",
  grade: "Grade 1 Science",
  titleFa: "علوم تجربی پایه اول",
  titleEn: "Grade 1 Science",

  academicYearFa: "۱۴۰۵–۱۴۰۶",
  academicYearEn: "1405–1406",

  bookCode: "106",
  lessons: 14,
  skills: 27,
  misconceptions: 12,
  assessmentItems: 54,
  diagnosticItems: 27,
  practiceItems: 27,

  engineering: {
    status: "pass",
    statusFa: "آمادگی مهندسی تأیید شده",
    statusEn: "Engineering readiness verified",
    qualityItemsPassed: 54,
  },

  runtime: {
    mode: "fail-closed",
    activationAllowed: false,
    productionActivationAllowed: false,
    statusFa: "فعال‌سازی دانش‌آموزی مسدود است",
    statusEn: "Learner activation remains blocked",
  },

  review: {
    genuineHumanDecisions: 0,
    accepted: false,
    statusFa: "در انتظار بازبینی واقعی آموزگار واجدصلاحیت",
    statusEn: "Qualified human teacher review pending",
  },

  lessonsPreview: [
    "زنگ علوم",
    "سلام، به من نگاه کن",
    "سالم باش، شاداب باش",
    "دنیای جانوران",
    "دنیای گیاهان",
    "زمین، خانه‌ی پرآب ما",
    "زمین، خانه‌ی سنگی ما",
    "چه می‌خواهم بسازم؟",
    "زمین، خانه‌ی خاکی ما",
    "در اطراف ما هوا وجود دارد",
    "دنیای سرد و گرم",
    "از خانه تا مدرسه",
    "آهن‌ربای من",
    "از گذشته تا آینده",
  ],

  skillPreview: [
    "مشاهده‌ی دقیق",
    "پرسشگری علمی",
    "شناخت حواس",
    "رفتارهای سلامت‌محور",
    "شناخت جانوران",
    "رشد و تغییر گیاه",
    "آب در زندگی",
    "مشاهده و دسته‌بندی سنگ‌ها",
    "طراحی و ساخت ساده",
    "شناخت خاک",
    "وجود هوا",
    "گرم و سرد",
    "حرکت در محیط",
    "جذب آهن‌ربایی",
    "تغییر فناوری در زمان",
  ],
} as const;
