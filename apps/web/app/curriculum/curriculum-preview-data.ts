@"
export const curriculumPreviewData = {
  grade: "Grade 1 Mathematics",

  learningGraph: {
    titleFa: "گراف مهارت یادگیری",
    titleEn: "Learning Graph",
    statusFa: "در حال آماده‌سازی",
    statusEn: "Preparation pending",
    skills: [
      {
        id: "G1-MATH-SKILL-001",
        titleFa: "شناخت اعداد",
        titleEn: "Number Recognition",
      },
      {
        id: "G1-MATH-SKILL-002",
        titleFa: "جمع و تفریق پایه",
        titleEn: "Basic Addition and Subtraction",
      },
    ],
  },

  diagnostic: {
    titleFa: "پیش‌نمایش ارزیابی تشخیصی",
    titleEn: "Diagnostic Preview",
    statusFa: "آماده بازبینی",
    statusEn: "Ready for review",
    items: 5,
  },

  practice: {
    titleFa: "پیش‌نمایش تمرین",
    titleEn: "Practice Preview",
    statusFa: "قرارداد تمرین آماده است",
    statusEn: "Practice contract prepared",
  },

  governance: {
    reviewFa: "بازبینی انسانی در انتظار",
    reviewEn: "Human review pending",
    releaseFa: "مسدود تا پایان بازبینی",
    releaseEn: "Blocked pending review",
  },
} as const;
"@ | Out-File -Encoding utf8 apps\web\app\curriculum\curriculum-preview-data.ts