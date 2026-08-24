// C1.8 read-only projection of canonical Grade 1 Mathematics artifacts.
// Canonical sources:
// - data/curriculum/ir/math/g1/learning-graph.json
// - data/curriculum/ir/math/g1/item-bank.json
// - data/curriculum/ir/math/g1/review-manifest.json
// - data/curriculum/ir/math/g1/qa-evidence-manifest.json
//
// Keep this projection synchronized with those artifacts. It contains no
// learner state and cannot change curriculum lifecycle state.

export const curriculumPreviewData = {
  curriculumId: "IR-MATH-G1",
  grade: "Grade 1 Mathematics",
  graphVersion: "0.1.0",
  itemBankVersion: "0.1.0",
  sourceSha256:
    "8C2323CE542ADCB4E53D79287CCCB16A050A2A63EF2484AC337ADDF076B118D4",

  learningGraph: {
    titleFa: "گراف مهارت یادگیری",
    titleEn: "Learning Graph",
    statusFa: "پیش‌نویس هم‌تراز با منبع",
    statusEn: "Source-aligned draft",
    totalSkills: 25,
    totalMisconceptions: 10,
    skills: [
      {
        id: "IR-MATH-G1-COUNT-001",
        titleFa: "شمارش تعدادهای کوچک تا ۵",
        titleEn: "IR-MATH-G1-COUNT-001",
      },
      {
        id: "IR-MATH-G1-PATT-002",
        titleFa: "تشخیص واحد تکرار در الگو",
        titleEn: "IR-MATH-G1-PATT-002",
      },
      {
        id: "IR-MATH-G1-ADD-003",
        titleFa: "شمارش رو به جلو پس از افزودن",
        titleEn: "IR-MATH-G1-ADD-003",
      },
      {
        id: "IR-MATH-G1-GEOM-004",
        titleFa: "مقایسهٔ شکل‌ها با گوشه و لبه",
        titleEn: "IR-MATH-G1-GEOM-004",
      },
      {
        id: "IR-MATH-G1-SUB-005",
        titleFa: "برداشتن و تعیین باقیمانده",
        titleEn: "IR-MATH-G1-SUB-005",
      },
    ],
  },

  diagnostic: {
    titleFa: "پیش‌نمایش ارزیابی تشخیصی",
    titleEn: "Diagnostic Preview",
    statusFa: "پیش‌نویس؛ در انتظار بازبینی انسانی",
    statusEn: "Draft; human review pending",
    items: 25,
  },

  practice: {
    titleFa: "پیش‌نمایش تمرین",
    titleEn: "Practice Preview",
    statusFa: "پیش‌نویس؛ در انتظار بازبینی انسانی",
    statusEn: "Draft; human review pending",
    items: 25,
  },

  governance: {
    reviewPhase: "engineering-readiness",
    reviewFa: "بازبینی واقعی آموزگار واجدصلاحیت در انتظار",
    reviewEn: "Qualified human teacher review pending",
    releaseState: "blocked_pending_human_review",
    releaseFa: "انتشار تا پایان بازبینی انسانی مسدود است",
    releaseEn: "Release blocked pending human review",
    productionActivationAllowed: false,
  },
} as const;
