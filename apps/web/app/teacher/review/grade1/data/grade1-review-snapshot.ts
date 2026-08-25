export const grade1ReviewSnapshot = {
  schemaVersion: "1.0.0",

  curriculum: {
    id: "IR-MATH-G1",
    titleFa: "ریاضی پایه اول",
    titleEn: "Grade 1 Mathematics",
    phaseFa: "مرحله B — بازبینی آموزگار",
    phaseEn: "Phase B — Teacher Review",
  },

  inventory: {
    learningGraph: {
      version: "0.1.0",
      skillCount: 25,
    },

    itemBank: {
      version: "0.1.0",
      diagnosticCount: 25,
      practiceCount: 25,
      totalItems: 50,
    },

    misconceptionTaxonomy: {
      count: 10,
    },

    totalReviewRecords: 75,
  },

  provenance: {
    source: "canonical-grade1-curriculum-artifacts",
    artifactBinding: "IR-MATH-G1",
    sourceControlled: true,
  },

  review: {
    reviewerType: "qualified_teacher",

    decisions: [
      "accept",
      "revise",
      "reject",
    ] as const,

    requiredEvidence: {
      reviewerReference: true,
      qualificationReference: true,
      humanAttestation: true,
      pedagogicalRationale: true,
    },

    checklist: [
      {
        id: "correctness",
        labelFa: "درستی آموزشی",
      },
      {
        id: "age_appropriateness",
        labelFa: "تناسب با پایه اول",
      },
      {
        id: "clarity",
        labelFa: "شفافیت",
      },
      {
        id: "curriculum_alignment",
        labelFa: "هم‌ترازی با برنامه درسی",
      },
      {
        id: "misconception_validity",
        labelFa: "اعتبار بدفهمی",
      },
      {
        id: "learning_usefulness",
        labelFa: "کارایی یادگیری",
      },
      {
        id: "accessibility",
        labelFa: "دسترس‌پذیری",
      },
    ],
  },

  governance: {
    releaseState: "blocked_pending_human_review",

    gates: {
      studentActivation: false,
      adaptiveRuntimeActivation: false,
      aiTutorActivation: false,
    },

    safetyRules: {
      aiCanGenerateAcceptanceEvidence: false,
      syntheticEvidenceAccepted: false,
      humanReviewRequired: true,
    },
  },

  ui: {
    sections: [
      {
        id: "skills",
        titleFa: "مهارت‌ها",
        count: 25,
      },
      {
        id: "diagnostic",
        titleFa: "آیتم‌های تشخیصی",
        count: 25,
      },
      {
        id: "practice",
        titleFa: "آیتم‌های تمرینی",
        count: 25,
      },
    ],

    draftStorage: {
      enabled: true,
      scope: "browser-local-only",
      isEvidence: false,
    },
  },
} as const;