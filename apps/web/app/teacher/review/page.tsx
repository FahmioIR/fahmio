"use client";

import { useEffect, useMemo, useState } from "react";

const API_BASE =
  process.env.NEXT_PUBLIC_LEARNING_ENGINE_URL ?? "http://127.0.0.1:8000";
const PREVIEW_MODE =
  process.env.NEXT_PUBLIC_TEACHER_REVIEW_PREVIEW === "1";

const PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
const CHECKLIST = [
  {
    key: "source_alignment",
    label: "هم‌ترازی با منبع",
    help: "آیا این مهارت یا سؤال واقعاً با محتوای کتاب درسی و هدف آموزشی همین فصل هماهنگ است؟",
    hint: "یعنی از دل محتوای همین فصل آمده باشد، نه خارج از موضوع.",
  },
  {
    key: "atomic_granularity",
    label: "اتمی بودن مهارت",
    help: "آیا این مهارت فقط یک توانایی مشخص را پوشش می‌دهد، نه چند مهارت مختلف را با هم؟",
    hint: "مهارت باید ریز، دقیق و فقط درباره یک چیز باشد.",
  },
  {
    key: "prerequisite_logic",
    label: "منطق پیش‌نیاز",
    help: "آیا پیش‌نیازهای نوشته‌شده واقعاً برای یادگیری این مهارت لازم و منطقی هستند؟",
    hint: "یعنی دانش‌آموز واقعاً باید قبل از این مهارت، آن پیش‌نیازها را بلد باشد.",
  },
  {
    key: "mastery_evidence",
    label: "شاهد تسلط",
    help: "آیا از پاسخ دانش‌آموز می‌توان واقعاً درباره تسلط او بر این مهارت نتیجه گرفت؟",
    hint: "سؤال یا فعالیت باید واقعاً همان مهارتی را بسنجد که ادعا می‌کند.",
  },
  {
    key: "misconception_mapping",
    label: "نگاشت بدفهمی",
    help: "آیا خطا یا بدفهمی رایج مرتبط با این مهارت درست شناسایی و به آن وصل شده است؟",
    hint: "یعنی سیستم بداند دانش‌آموز احتمالاً کجای مفهوم را اشتباه فهمیده است.",
  },
  {
    key: "diagnostic_clarity",
    label: "شفافیت سؤال تشخیصی",
    help: "آیا صورت سؤال روشن، دقیق و بدون ابهام نوشته شده است؟",
    hint: "دانش‌آموز باید دقیقاً بداند سؤال چه می‌خواهد.",
  },
  {
    key: "age_appropriate_language",
    label: "زبان مناسب پایه هشتم",
    help: "آیا متن مهارت یا سؤال برای دانش‌آموز پایه هشتم روان، قابل‌فهم و متناسب با سن اوست؟",
    hint: "نه بیش از حد تخصصی، نه مبهم و نه پیچیده‌تر از سطح پایه هشتم.",
  },
] as const;

const PREVIEW_BATCHES: BatchSummary[] = [
  {
    key: "ch01",
    batch_id: "CH01-BATCH-01-DEMO",
    title_fa: "فصل ۱ · عددهای صحیح و گویا",
    chapter_ids: ["IR-MATH-G8-CH-01"],
    skill_count: 20,
    diagnostic_count: 20,
    accepted_skill_count: 0,
  },
  {
    key: "ch02-ch03",
    batch_id: "CH02-CH03-BATCH-02-DEMO",
    title_fa: "فصل‌های ۲ و ۳ · عددهای اول و چندضلعی‌ها",
    chapter_ids: ["IR-MATH-G8-CH-02", "IR-MATH-G8-CH-03"],
    skill_count: 34,
    diagnostic_count: 34,
    accepted_skill_count: 0,
  },
  {
    key: "ch04-ch06",
    batch_id: "CH04-CH06-BATCH-03-DEMO",
    title_fa: "فصل‌های ۴ تا ۶ · جبر و معادله، بردار و مختصات، مثلث",
    chapter_ids: [
      "IR-MATH-G8-CH-04",
      "IR-MATH-G8-CH-05",
      "IR-MATH-G8-CH-06",
    ],
    skill_count: 44,
    diagnostic_count: 44,
    accepted_skill_count: 0,
  },
];

type ChecklistKey = (typeof CHECKLIST)[number]["key"];
type Decision = "accept" | "revise" | "reject" | null;

type Skill = {
  id: string;
  chapter_id: string;
  title_fa: string;
  description_fa: string;
  prerequisite_ids: string[];
  mastery_evidence: string[];
  misconception_ids: string[];
};

type Diagnostic = {
  id: string;
  skill_ids: string[];
  prompt_fa: string;
  options_fa: string[];
  correct_option_index: number;
  misconception_ids: string[];
};

type BatchSummary = {
  key: string;
  batch_id: string;
  title_fa: string;
  chapter_ids: string[];
  skill_count: number;
  diagnostic_count: number;
  accepted_skill_count: number;
};

type Batch = {
  key: string;
  batch_id: string;
  title_fa: string;
  chapter_ids: string[];
  skills: Skill[];
  diagnostics: Diagnostic[];
  accepted_skill_count: number;
};

type ChecklistState = Record<ChecklistKey, boolean | null>;

type ReviewDecision = {
  id: string;
  decision: Decision;
  rationale: string;
  checklist: ChecklistState;
};

type Draft = {
  skill_decisions: ReviewDecision[];
  diagnostic_decisions: ReviewDecision[];
  human_attestation: boolean;
};

type Reviewer = {
  reviewer_id: string;
  reviewer_name: string;
  reviewer_role: string;
  qualification_evidence: {
    kind: string;
    reference: string;
  };
};

function faNumber(value: number | string): string {
  return String(value).replace(/\d/g, (digit) => PERSIAN_DIGITS[Number(digit)]);
}

function emptyChecklist(): ChecklistState {
  return {
    source_alignment: null,
    atomic_granularity: null,
    prerequisite_logic: null,
    mastery_evidence: null,
    misconception_mapping: null,
    diagnostic_clarity: null,
    age_appropriate_language: null,
  };
}

function demoBatch(key: string): Batch {
  const summary =
    PREVIEW_BATCHES.find((item) => item.key === key) ?? PREVIEW_BATCHES[0];
  const skills = Array.from({ length: summary.skill_count }, (_, index) => ({
    id: `DEMO-${summary.key.toUpperCase()}-SKILL-${String(index + 1).padStart(3, "0")}`,
    chapter_id: summary.chapter_ids[Math.min(index, summary.chapter_ids.length - 1)],
    title_fa: `مهارت نمونه ${faNumber(index + 1)}`,
    description_fa:
      "این محتوای نمایشی فقط برای بررسی ظاهر و تجربه کاربری پنل است و جزو محتوای واقعی برنامه درسی نیست.",
    prerequisite_ids:
      index === 0
        ? []
        : [
            `DEMO-${summary.key.toUpperCase()}-SKILL-${String(index).padStart(3, "0")}`,
          ],
    mastery_evidence: ["دانش‌آموز بتواند مفهوم را با یک مثال توضیح دهد."],
    misconception_ids: [
      `DEMO-${summary.key.toUpperCase()}-MIS-${String(index + 1).padStart(3, "0")}`,
    ],
  }));

  const diagnostics = skills.map((skill, index) => ({
    id: `DEMO-${summary.key.toUpperCase()}-DIAG-${String(index + 1).padStart(3, "0")}`,
    skill_ids: [skill.id],
    prompt_fa: `سؤال نمایشی ${faNumber(index + 1)} برای بررسی رابط کاربری`,
    options_fa: ["گزینه نمونه الف", "گزینه نمونه ب", "گزینه نمونه پ", "گزینه نمونه ت"],
    correct_option_index: 1,
    misconception_ids: [
      `DEMO-${summary.key.toUpperCase()}-MIS-${String(index + 1).padStart(3, "0")}`,
    ],
  }));

  return {
    key: summary.key,
    batch_id: summary.batch_id,
    title_fa: summary.title_fa,
    chapter_ids: summary.chapter_ids,
    skills,
    diagnostics,
    accepted_skill_count: 0,
  };
}

function emptyDraft(batch: Batch): Draft {
  return {
    skill_decisions: batch.skills.map((item) => ({
      id: item.id,
      decision: null,
      rationale: "",
      checklist: emptyChecklist(),
    })),
    diagnostic_decisions: batch.diagnostics.map((item) => ({
      id: item.id,
      decision: null,
      rationale: "",
      checklist: emptyChecklist(),
    })),
    human_attestation: false,
  };
}

function demoChecklist(decision: Exclude<Decision, null>, index: number): ChecklistState {
  if (decision === "accept") {
    return {
      source_alignment: true,
      atomic_granularity: true,
      prerequisite_logic: true,
      mastery_evidence: true,
      misconception_mapping: true,
      diagnostic_clarity: true,
      age_appropriate_language: true,
    };
  }

  if (decision === "revise") {
    return {
      source_alignment: true,
      atomic_granularity: true,
      prerequisite_logic: index % 2 === 0 ? false : true,
      mastery_evidence: true,
      misconception_mapping: true,
      diagnostic_clarity: index % 2 === 0 ? true : false,
      age_appropriate_language: true,
    };
  }

  return {
    source_alignment: index % 2 === 0 ? false : true,
    atomic_granularity: false,
    prerequisite_logic: false,
    mastery_evidence: false,
    misconception_mapping: true,
    diagnostic_clarity: false,
    age_appropriate_language: true,
  };
}

function demoCompletedDraft(batch: Batch): Draft {
  const build = (id: string, index: number, kind: "مهارت" | "سؤال"): ReviewDecision => {
    const cycle = index % 10;
    const decision: Exclude<Decision, null> =
      cycle < 7 ? "accept" : cycle < 9 ? "revise" : "reject";

    const rationale =
      decision === "accept"
        ? `نمونه نمایشی: ${kind} با هدف آموزشی و سطح پایه هشتم هم‌خوان است و برای نمایش جریان کامل تأیید شده است.`
        : decision === "revise"
          ? `نمونه نمایشی: ${kind} قابل استفاده است اما برای شفافیت بیشتر یا اصلاح پیش‌نیاز به بازنگری نیاز دارد.`
          : `نمونه نمایشی: ${kind} برای نمایش حالت رد، نیازمند بازطراحی جدی در سنجش یا صورت‌بندی در نظر گرفته شده است.`;

    return {
      id,
      decision,
      rationale,
      checklist: demoChecklist(decision, index),
    };
  };

  return {
    skill_decisions: batch.skills.map((item, index) =>
      build(item.id, index, "مهارت"),
    ),
    diagnostic_decisions: batch.diagnostics.map((item, index) =>
      build(item.id, index, "سؤال"),
    ),
    human_attestation: false,
  };
}

function decisionLabel(value: Decision): string {
  if (value === "accept") return "تأیید";
  if (value === "revise") return "نیازمند اصلاح";
  if (value === "reject") return "رد";
  return "بدون تصمیم";
}

function DecisionButtons({
  value,
  onChange,
}: {
  value: Decision;
  onChange: (value: Exclude<Decision, null>) => void;
}) {
  const values: Array<[Exclude<Decision, null>, string]> = [
    ["accept", "تأیید"],
    ["revise", "اصلاح"],
    ["reject", "رد"],
  ];

  return (
    <div className="grid grid-cols-3 gap-2">
      {values.map(([key, label]) => (
        <button
          key={key}
          type="button"
          onClick={() => onChange(key)}
          className={`rounded-xl border px-3 py-2 text-sm font-semibold transition ${
            value === key
              ? key === "accept"
                ? "border-emerald-500 bg-emerald-50 text-emerald-800"
                : key === "revise"
                  ? "border-amber-500 bg-amber-50 text-amber-800"
                  : "border-rose-500 bg-rose-50 text-rose-800"
              : "border-slate-200 bg-white text-slate-600 hover:border-slate-300"
          }`}
        >
          {label}
        </button>
      ))}
    </div>
  );
}

function ChecklistEditor({
  value,
  onChange,
}: {
  value: ChecklistState;
  onChange: (key: ChecklistKey, value: boolean) => void;
}) {
  const [openKey, setOpenKey] = useState<ChecklistKey | null>(null);

  return (
    <div>
      <div className="mb-3 flex items-center justify-between gap-3">
        <p className="text-sm font-bold text-slate-800">معیارهای بازبینی</p>
        <p className="text-xs text-slate-500">روی فلش هر معیار بزنید تا توضیح باز شود.</p>
      </div>

      <div className="grid gap-2 sm:grid-cols-2">
        {CHECKLIST.map((item) => {
          const isOpen = openKey === item.key;

          return (
            <div
              key={item.key}
              className={`overflow-hidden rounded-2xl border transition ${
                isOpen
                  ? "border-sky-200 bg-sky-50/50"
                  : "border-slate-200 bg-slate-50"
              }`}
            >
              <div className="flex items-center gap-2 p-2.5">
                <button
                  type="button"
                  aria-expanded={isOpen}
                  aria-label={`توضیح ${item.label}`}
                  onClick={() => setOpenKey(isOpen ? null : item.key)}
                  className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-white text-lg font-black text-slate-600 ring-1 ring-slate-200 transition hover:bg-sky-50 hover:text-sky-700"
                >
                  <span
                    aria-hidden="true"
                    className={`transition-transform ${isOpen ? "rotate-180" : ""}`}
                  >
                    ⌄
                  </span>
                </button>

                <span className="min-w-0 flex-1 text-sm font-semibold text-slate-700">
                  {item.label}
                </span>

                <div className="flex shrink-0 gap-1">
                  <button
                    type="button"
                    onClick={() => onChange(item.key, true)}
                    className={`rounded-lg px-2.5 py-1.5 text-xs font-bold ${
                      value[item.key] === true
                        ? "bg-emerald-600 text-white"
                        : "bg-white text-slate-500 ring-1 ring-slate-200"
                    }`}
                  >
                    بله
                  </button>
                  <button
                    type="button"
                    onClick={() => onChange(item.key, false)}
                    className={`rounded-lg px-2.5 py-1.5 text-xs font-bold ${
                      value[item.key] === false
                        ? "bg-rose-600 text-white"
                        : "bg-white text-slate-500 ring-1 ring-slate-200"
                    }`}
                  >
                    خیر
                  </button>
                </div>
              </div>

              {isOpen && (
                <div className="border-t border-sky-100 bg-white px-4 py-3 text-sm leading-7 text-slate-600">
                  <p>{item.help}</p>
                  <p className="mt-1 text-xs font-semibold text-sky-700">{item.hint}</p>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default function TeacherReviewPage() {
  const initialPreviewBatch = demoBatch("ch01");
  const [reviewerId, setReviewerId] = useState("");
  const [reviewerName, setReviewerName] = useState("");
  const [evidenceKind, setEvidenceKind] = useState("teaching_credential");
  const [evidenceReference, setEvidenceReference] = useState("");
  const [accessCode, setAccessCode] = useState("");
  const [token, setToken] = useState("");
  const [demoMode, setDemoMode] = useState(PREVIEW_MODE);
  const [reviewer, setReviewer] = useState<Reviewer | null>(() =>
    PREVIEW_MODE
      ? {
          reviewer_id: "DEMO-NON-HUMAN",
          reviewer_name: "دموی محصول — بدون بازبین انسانی",
          reviewer_role: "demo_only",
          qualification_evidence: {
            kind: "demo_only",
            reference: "NON-AUTHORITATIVE",
          },
        }
      : null,
  );
  const [catalog, setCatalog] = useState<BatchSummary[]>(() =>
    PREVIEW_MODE ? [PREVIEW_BATCHES[0]] : [],
  );
  const [batchKey, setBatchKey] = useState("ch01");
  const [batch, setBatch] = useState<Batch | null>(() =>
    PREVIEW_MODE ? initialPreviewBatch : null,
  );
  const [draft, setDraft] = useState<Draft | null>(() =>
    PREVIEW_MODE ? demoCompletedDraft(initialPreviewBatch) : null,
  );
  const [tab, setTab] = useState<"skills" | "diagnostics">("skills");
  const [status, setStatus] = useState(
    PREVIEW_MODE
      ? "دموی کامل فصل ۱ — تصمیم‌ها نمونه و ارسال واقعی غیرفعال است"
      : "آماده",
  );
  const [error, setError] = useState("");
  const [submissionId, setSubmissionId] = useState("");
  const [loadingBatch, setLoadingBatch] = useState(false);

  useEffect(() => {
    if (PREVIEW_MODE || demoMode || !token || !draft || !batch) return;

    const activeKey = batch.key;
    const timer = window.setTimeout(async () => {
      setStatus("در حال ذخیره خودکار…");

      try {
        const response = await fetch(
          `${API_BASE}/v1/teacher-review/drafts/${activeKey}`,
          {
            method: "PUT",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
            body: JSON.stringify(draft),
          },
        );

        if (!response.ok) {
          throw new Error("ذخیره خودکار انجام نشد.");
        }

        setStatus("ذخیره شد");
      } catch (cause) {
        setStatus("خطا در ذخیره خودکار");
        setError(cause instanceof Error ? cause.message : "خطای ناشناخته");
      }
    }, 700);

    return () => window.clearTimeout(timer);
  }, [batch, demoMode, draft, token]);

  const progress = useMemo(() => {
    if (!draft) return { done: 0, total: 0 };

    const items = [...draft.skill_decisions, ...draft.diagnostic_decisions];
    const done = items.filter(
      (item) =>
        item.decision !== null &&
        item.rationale.trim().length >= 8 &&
        Object.values(item.checklist).every((value) => value !== null),
    ).length;

    return { done, total: items.length };
  }, [draft]);

  const totalReviewable = useMemo(
    () => catalog.reduce((sum, item) => sum + item.skill_count, 0),
    [catalog],
  );

  const demoSummary = useMemo(() => {
    if (!draft || !demoMode) {
      return { accept: 0, revise: 0, reject: 0 };
    }

    const all = [...draft.skill_decisions, ...draft.diagnostic_decisions];

    return {
      accept: all.filter((item) => item.decision === "accept").length,
      revise: all.filter((item) => item.decision === "revise").length,
      reject: all.filter((item) => item.decision === "reject").length,
    };
  }, [demoMode, draft]);

  function startChapterOneDemo() {
    const demo = demoBatch("ch01");

    setDemoMode(true);
    setToken("");
    setReviewer({
      reviewer_id: "DEMO-NON-HUMAN",
      reviewer_name: "دموی محصول — بدون بازبین انسانی",
      reviewer_role: "demo_only",
      qualification_evidence: {
        kind: "demo_only",
        reference: "NON-AUTHORITATIVE",
      },
    });
    setCatalog([PREVIEW_BATCHES[0]]);
    setBatchKey("ch01");
    setBatch(demo);
    setDraft(demoCompletedDraft(demo));
    setTab("skills");
    setSubmissionId("");
    setError("");
    setStatus("دموی کامل فصل ۱ — ۴۰ مورد با تصمیم نمونه تکمیل شده است");
  }

  function exitDemo() {
    if (PREVIEW_MODE) return;

    setDemoMode(false);
    setReviewer(null);
    setCatalog([]);
    setBatch(null);
    setDraft(null);
    setToken("");
    setSubmissionId("");
    setError("");
    setStatus("آماده");
  }

  async function loadBatch(nextKey: string, sessionToken: string) {
    setError("");
    setSubmissionId("");
    setLoadingBatch(true);
    setStatus("در حال دریافت بسته بازبینی…");

    try {
      if (PREVIEW_MODE || demoMode) {
        const demo = demoBatch("ch01");
        setBatchKey("ch01");
        setBatch(demo);
        setDraft(demoCompletedDraft(demo));
        setTab("skills");
        setStatus("دموی کامل فصل ۱ — تصمیم‌ها نمونه و ارسال واقعی غیرفعال است");
        return;
      }

      const auth = { Authorization: `Bearer ${sessionToken}` };
      const [batchResponse, draftResponse] = await Promise.all([
        fetch(`${API_BASE}/v1/teacher-review/batches/${nextKey}`, {
          headers: auth,
        }),
        fetch(`${API_BASE}/v1/teacher-review/drafts/${nextKey}`, {
          headers: auth,
        }),
      ]);

      if (!batchResponse.ok || !draftResponse.ok) {
        throw new Error("دریافت بسته بازبینی از سرور ناموفق بود.");
      }

      const batchPayload = (await batchResponse.json()) as Batch;
      const draftPayload = (await draftResponse.json()) as { draft: Draft };

      setBatchKey(nextKey);
      setBatch(batchPayload);
      setDraft(draftPayload.draft);
      setTab("skills");
      setStatus("بسته آماده است — ذخیره خودکار فعال است");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "خطای ناشناخته");
      setStatus("دریافت بسته ناموفق بود");
    } finally {
      setLoadingBatch(false);
    }
  }

  async function login() {
    setError("");
    setStatus("در حال ورود…");

    try {
      const response = await fetch(`${API_BASE}/v1/teacher-review/session`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          access_code: accessCode,
          reviewer_id: reviewerId,
          reviewer_name: reviewerName,
          qualification_evidence: {
            kind: evidenceKind,
            reference: evidenceReference,
          },
        }),
      });

      if (!response.ok) {
        throw new Error("ورود معلم ناموفق بود. اطلاعات یا کد دسترسی را بررسی کنید.");
      }

      const session = await response.json();
      const sessionToken = session.session_token as string;
      setToken(sessionToken);
      setReviewer(session.reviewer);

      const catalogResponse = await fetch(`${API_BASE}/v1/teacher-review/batches`, {
        headers: { Authorization: `Bearer ${sessionToken}` },
      });

      if (!catalogResponse.ok) {
        throw new Error("دریافت فهرست مسیرهای بازبینی ناموفق بود.");
      }

      const catalogPayload = (await catalogResponse.json()) as BatchSummary[];
      setCatalog(catalogPayload);
      await loadBatch(catalogPayload[0]?.key ?? "ch01", sessionToken);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "خطای ناشناخته");
      setStatus("ورود ناموفق");
    }
  }

  function updateDecision(
    section: "skill_decisions" | "diagnostic_decisions",
    index: number,
    updater: (item: ReviewDecision) => ReviewDecision,
  ) {
    setDraft((current) => {
      if (!current) return current;

      const items = [...current[section]];
      items[index] = updater(items[index]);

      return {
        ...current,
        [section]: items,
      };
    });
  }

  async function submit() {
    if (!draft || !token || PREVIEW_MODE || demoMode || !batch) return;

    setError("");
    setStatus("در حال ثبت بازبینی انسانی…");

    try {
      const response = await fetch(
        `${API_BASE}/v1/teacher-review/submit/${batch.key}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify(draft),
        },
      );

      const payload = await response.json();

      if (!response.ok) {
        throw new Error(payload.detail ?? "ثبت نهایی بازبینی ناموفق بود.");
      }

      setSubmissionId(payload.submission_id);
      setStatus("بازبینی ثبت شد و منتظر چرخهٔ پذیرش گیت‌هاب است");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "خطای ناشناخته");
      setStatus("ثبت ناموفق");
    }
  }

  if (!PREVIEW_MODE && !reviewer) {
    return (
      <main
        dir="rtl"
        className="min-h-screen bg-slate-50 px-4 py-10 text-slate-900 sm:px-8"
      >
        <div className="mx-auto max-w-3xl">
          <div className="mb-8 rounded-3xl bg-slate-950 p-7 text-white shadow-xl">
            <p className="mb-2 text-sm font-semibold text-sky-300">
              فهمیو · بازبینی آموزشی
            </p>
            <h1 className="text-3xl font-black sm:text-4xl">
              بازبینی آموزشی ریاضی پایه هشتم
            </h1>
            <p className="mt-4 leading-8 text-slate-300">
              سه مسیر محتوایی برای بازبینی انسانی آماده است. هویت و صلاحیت معلم همراه با تصمیم‌ها و دلایل ثبت می‌شود و فعال‌سازی محتوا همچنان فقط پس از عبور از دروازه‌های ایمنی مجاز است.
            </p>
          </div>

          <section className="space-y-4 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <label className="block">
              <span className="mb-2 block text-sm font-bold">شناسه معلم</span>
              <input
                value={reviewerId}
                onChange={(event) => setReviewerId(event.target.value)}
                className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none focus:border-sky-500"
              />
            </label>

            <label className="block">
              <span className="mb-2 block text-sm font-bold">نام و نام خانوادگی</span>
              <input
                value={reviewerName}
                onChange={(event) => setReviewerName(event.target.value)}
                className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none focus:border-sky-500"
              />
            </label>

            <label className="block">
              <span className="mb-2 block text-sm font-bold">نوع مدرک صلاحیت</span>
              <select
                value={evidenceKind}
                onChange={(event) => setEvidenceKind(event.target.value)}
                className="w-full rounded-xl border border-slate-300 px-4 py-3"
              >
                <option value="teaching_credential">مدرک تدریس</option>
                <option value="school_employment">اشتغال در مدرسه</option>
                <option value="institutional_attestation">تأیید مؤسسه آموزشی</option>
                <option value="other_verifiable">مرجع قابل راستی‌آزمایی دیگر</option>
              </select>
            </label>

            <label className="block">
              <span className="mb-2 block text-sm font-bold">مرجع مدرک</span>
              <input
                value={evidenceReference}
                onChange={(event) => setEvidenceReference(event.target.value)}
                placeholder="شماره/شناسه/مرجع قابل بررسی"
                className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none focus:border-sky-500"
              />
            </label>

            <label className="block">
              <span className="mb-2 block text-sm font-bold">کد دسترسی پنل</span>
              <input
                type="password"
                value={accessCode}
                onChange={(event) => setAccessCode(event.target.value)}
                className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none focus:border-sky-500"
              />
            </label>

            {error && (
              <p className="rounded-xl bg-rose-50 p-3 text-sm text-rose-700">{error}</p>
            )}

            <button
              type="button"
              onClick={login}
              className="w-full rounded-xl bg-slate-950 px-5 py-3 font-bold text-white hover:bg-slate-800"
            >
              شروع بازبینی به‌عنوان معلم
            </button>

            <div className="flex items-center gap-3 py-1 text-xs text-slate-400">
              <span className="h-px flex-1 bg-slate-200" />
              یا
              <span className="h-px flex-1 bg-slate-200" />
            </div>

            <button
              type="button"
              onClick={startChapterOneDemo}
              className="w-full rounded-xl border border-sky-200 bg-sky-50 px-5 py-3 font-black text-sky-800 transition hover:bg-sky-100"
            >
              مشاهده دموی کامل فصل ۱ — بدون نیاز به ورود
            </button>
            <p className="text-center text-xs leading-6 text-slate-500">
              در حالت دمو، تصمیم‌ها و توضیح‌ها فقط نمونه‌اند و هیچ تأیید یا فعال‌سازی واقعی محتوا ثبت نمی‌شود.
            </p>
          </section>
        </div>
      </main>
    );
  }

  if (!batch || !draft || !reviewer) {
    return (
      <main dir="rtl" className="min-h-screen bg-slate-50 p-8">
        در حال آماده‌سازی پنل…
      </main>
    );
  }

  const items = tab === "skills" ? batch.skills : batch.diagnostics;
  const decisions =
    tab === "skills" ? draft.skill_decisions : draft.diagnostic_decisions;
  const section =
    tab === "skills" ? "skill_decisions" : "diagnostic_decisions";

  return (
    <main dir="rtl" className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-5 px-4 py-6 sm:px-8 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="mb-2 flex flex-wrap items-center gap-2">
              <span className="rounded-full bg-sky-100 px-3 py-1 text-xs font-bold text-sky-800">
                جریان تصمیم آموزشی
              </span>
              {demoMode && (
                <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-bold text-amber-800">
                  دموی فصل ۱ · تصمیم‌های نمونه · بدون پذیرش واقعی
                </span>
              )}
            </div>
            <h1 className="text-2xl font-black sm:text-3xl">
              از شاهد به تصمیم آموزشی · {batch.title_fa}
            </h1>
            <p className="mt-2 text-sm text-slate-500">
              {reviewer.reviewer_name} · {reviewer.reviewer_id}
            </p>
            {demoMode && !PREVIEW_MODE && (
              <button
                type="button"
                onClick={exitDemo}
                className="mt-3 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-bold text-slate-600 hover:bg-slate-50"
              >
                خروج از دمو و بازگشت به ورود معلم
              </button>
            )}
          </div>

          <div className="grid grid-cols-4 gap-2 text-center">
            <div className="rounded-2xl bg-slate-950 px-4 py-3 text-white">
              <strong className="block text-xl">{faNumber(batch.skills.length)}</strong>
              <span className="text-xs text-slate-300">مهارت این بسته</span>
            </div>
            <div className="rounded-2xl bg-white px-4 py-3 ring-1 ring-slate-200">
              <strong className="block text-xl">{faNumber(batch.diagnostics.length)}</strong>
              <span className="text-xs text-slate-500">سؤال این بسته</span>
            </div>
            <div className="rounded-2xl bg-white px-4 py-3 ring-1 ring-slate-200">
              <strong className="block text-xl">{faNumber(totalReviewable)}</strong>
              <span className="text-xs text-slate-500">کل مهارت‌ها</span>
            </div>
            <div className="rounded-2xl bg-emerald-50 px-4 py-3 text-emerald-900 ring-1 ring-emerald-200">
              <strong className="block text-xl">{faNumber(progress.done)}</strong>
              <span className="text-xs">کامل‌شده</span>
            </div>
          </div>
        </div>
      </header>

      <section
        aria-label="جریان تصمیم آموزشی"
        className="mx-auto max-w-7xl px-4 pt-6 sm:px-8"
      >
        <div className="rounded-3xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
          <div className="mb-4">
            <p className="text-xs font-bold text-sky-700">مسیر بازبینی</p>
            <h2 className="mt-1 text-lg font-black text-slate-950 sm:text-xl">
              هر مورد را از شاهد تا تصمیم نهایی دنبال کن
            </h2>
            <p className="mt-2 text-sm leading-7 text-slate-600">
              ابتدا شواهد را بررسی کن، وضعیت مهارت را بفهم، تصمیم بگیر، دلیل را ثبت کن و در پایان بازبینی را با هویت واقعی خودت نهایی کن.
            </p>
          </div>

          <ol className="grid gap-2 sm:grid-cols-5">
            {[
              ["۱", "شاهد", "آنچه واقعاً ثبت شده"],
              ["۲", "وضعیت مهارت", "آنچه نیاز به توجه دارد"],
              ["۳", "تصمیم", "تأیید، اصلاح یا رد"],
              ["۴", "دلیل", "چرایی تصمیم معلم"],
              ["۵", "ثبت نتیجه", "بازبینی قابل پیگیری"],
            ].map(([step, title, text]) => (
              <li
                key={step}
                className="rounded-2xl border border-slate-200 bg-slate-50 p-3"
              >
                <span className="text-xs font-black text-sky-700">{step}</span>
                <strong className="mt-1 block text-sm text-slate-950">
                  {title}
                </strong>
                <span className="mt-1 block text-xs leading-5 text-slate-500">
                  {text}
                </span>
              </li>
            ))}
          </ol>
        </div>
      </section>
      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-6 sm:px-8 lg:grid-cols-[300px_1fr]">
        <aside className="h-fit space-y-4 lg:sticky lg:top-6">
          <section className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
            <p className="text-xs font-bold text-slate-400">مسیرهای بازبینی</p>
            <div className="mt-3 space-y-2">
              {catalog.map((item, index) => (
                <button
                  key={item.key}
                  type="button"
                  disabled={loadingBatch}
                  onClick={() => void loadBatch(item.key, token)}
                  className={`w-full rounded-2xl border p-3 text-right transition ${
                    batchKey === item.key
                      ? "border-sky-500 bg-sky-50"
                      : "border-slate-200 bg-white hover:border-slate-300"
                  }`}
                >
                  <span className="block text-xs font-bold text-sky-700">
                    بسته {faNumber(index + 1)}
                  </span>
                  <strong className="mt-1 block text-sm leading-6">{item.title_fa}</strong>
                  <span className="mt-1 block text-xs text-slate-500">
                    {faNumber(item.skill_count)} مهارت · {faNumber(item.diagnostic_count)} سؤال
                  </span>
                </button>
              ))}
            </div>
          </section>

          {demoMode && (
            <section className="rounded-3xl border border-amber-200 bg-amber-50 p-5 shadow-sm">
              <p className="text-xs font-bold text-amber-700">خلاصه دموی فصل ۱</p>
              <div className="mt-3 grid grid-cols-3 gap-2 text-center">
                <div className="rounded-xl bg-white p-2">
                  <strong className="block text-lg text-emerald-700">{faNumber(demoSummary.accept)}</strong>
                  <span className="text-[11px] text-slate-500">تأیید نمونه</span>
                </div>
                <div className="rounded-xl bg-white p-2">
                  <strong className="block text-lg text-amber-700">{faNumber(demoSummary.revise)}</strong>
                  <span className="text-[11px] text-slate-500">اصلاح نمونه</span>
                </div>
                <div className="rounded-xl bg-white p-2">
                  <strong className="block text-lg text-rose-700">{faNumber(demoSummary.reject)}</strong>
                  <span className="text-[11px] text-slate-500">رد نمونه</span>
                </div>
              </div>
              <p className="mt-3 text-xs leading-6 text-amber-800">
                این اعداد فقط برای نمایش جریان کامل محصول هستند و هیچ رکورد انسانی یا acceptance واقعی ایجاد نمی‌کنند.
              </p>
            </section>
          )}

          <section className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
            <p className="text-xs font-bold text-slate-400">پیشرفت این بازبینی</p>
            <p className="mt-2 text-sm font-semibold leading-6">{status}</p>
            <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-sky-600 transition-all"
                style={{
                  width:
                    progress.total > 0
                      ? `${(progress.done / progress.total) * 100}%`
                      : "0%",
                }}
              />
            </div>
            <p className="mt-2 text-xs text-slate-500">
              {faNumber(progress.done)} از {faNumber(progress.total)} مورد این بسته
            </p>
          </section>

          <section className="rounded-3xl border border-slate-200 bg-white p-4 shadow-sm">
            <button
              type="button"
              onClick={() => setTab("skills")}
              className={`mb-2 w-full rounded-xl px-4 py-3 text-right font-bold ${
                tab === "skills"
                  ? "bg-slate-950 text-white"
                  : "bg-slate-50 text-slate-700"
              }`}
            >
              مهارت‌ها · {faNumber(batch.skills.length)}
            </button>
            <button
              type="button"
              onClick={() => setTab("diagnostics")}
              className={`w-full rounded-xl px-4 py-3 text-right font-bold ${
                tab === "diagnostics"
                  ? "bg-slate-950 text-white"
                  : "bg-slate-50 text-slate-700"
              }`}
            >
              سؤال‌های تشخیصی · {faNumber(batch.diagnostics.length)}
            </button>
          </section>

          <section className="rounded-3xl border border-slate-200 bg-white p-5 text-sm leading-7 text-slate-600 shadow-sm">
            <strong className="block text-slate-900">مرز ایمنی بازبینی</strong>
            {demoMode
              ? "در حالت دمو، تصمیم‌ها و معیارها از قبل با دادهٔ نمونه پر شده‌اند تا مسیر کامل محصول دیده شود؛ هیچ‌کدام بازبینی انسانی محسوب نمی‌شوند."
              : "تصمیم «تأیید» فقط وقتی معتبر است که هر هفت معیار بازبینی مثبت باشند. ثبت آنلاین فقط یک رکورد بازبینی می‌سازد. اعمال پذیرش روی برنامهٔ درسی در چرخهٔ جداگانهٔ مرحلهٔ ۱٫۴ انجام می‌شود و پیش‌نیازهای کل گراف را کنترل می‌کند."}
          </section>
        </aside>

        <section className="space-y-4">
          {items.map((rawItem, index) => {
            const review = decisions[index];
            const isSkill = tab === "skills";
            const skill = rawItem as Skill;
            const diagnostic = rawItem as Diagnostic;

            return (
              <article
                key={review.id}
                className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6"
              >
                <div className="mb-5 flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                  <div>
                    <p className="mb-1 text-xs font-bold text-sky-700">
                      {isSkill ? "مهارت" : "سؤال تشخیصی"} {faNumber(index + 1)}
                    </p>
                    <h2 className="text-lg font-black leading-8">
                      {isSkill ? skill.title_fa : diagnostic.prompt_fa}
                    </h2>
                    <code className="mt-2 block text-left text-xs text-slate-400">
                      {review.id}
                    </code>
                  </div>
                  <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-bold text-slate-600">
                    {decisionLabel(review.decision)}
                  </span>
                </div>

                {isSkill ? (
                  <div className="mb-5 grid gap-3 text-sm leading-7 text-slate-600 sm:grid-cols-2">
                    <p className="rounded-2xl bg-slate-50 p-4">{skill.description_fa}</p>
                    <div className="rounded-2xl bg-slate-50 p-4">
                      <strong className="block text-slate-900">پیش‌نیازها</strong>
                      {skill.prerequisite_ids.length
                        ? skill.prerequisite_ids.join("، ")
                        : "بدون پیش‌نیاز"}
                    </div>
                  </div>
                ) : (
                  <div className="mb-5 rounded-2xl bg-slate-50 p-4">
                    <ol className="grid gap-2 sm:grid-cols-2">
                      {diagnostic.options_fa.map((option, optionIndex) => (
                        <li
                          key={`${diagnostic.id}-${optionIndex}`}
                          className={`rounded-xl border px-3 py-2 text-sm ${
                            optionIndex === diagnostic.correct_option_index
                              ? "border-emerald-300 bg-emerald-50"
                              : "border-slate-200 bg-white"
                          }`}
                        >
                          {faNumber(optionIndex + 1)}. {option}
                          {optionIndex === diagnostic.correct_option_index && (
                            <span className="mr-2 text-xs font-bold text-emerald-700">
                              کلید پاسخ
                            </span>
                          )}
                        </li>
                      ))}
                    </ol>
                  </div>
                )}

                <div className="grid gap-5 xl:grid-cols-[280px_1fr]">
                  <DecisionButtons
                    value={review.decision}
                    onChange={(decision) =>
                      updateDecision(section, index, (current) => ({
                        ...current,
                        decision,
                      }))
                    }
                  />

                  <label>
                    <span className="mb-2 block text-sm font-bold">دلیل تصمیم</span>
                    <textarea
                      rows={3}
                      value={review.rationale}
                      onChange={(event) =>
                        updateDecision(section, index, (current) => ({
                          ...current,
                          rationale: event.target.value,
                        }))
                      }
                      placeholder="دلیل حرفه‌ای و مشخص بازبین…"
                      className="w-full rounded-xl border border-slate-300 px-4 py-3 text-sm leading-7 outline-none focus:border-sky-500"
                    />
                  </label>
                </div>

                <div className="mt-5">
                  <ChecklistEditor
                    value={review.checklist}
                    onChange={(key, value) =>
                      updateDecision(section, index, (current) => ({
                        ...current,
                        checklist: {
                          ...current.checklist,
                          [key]: value,
                        },
                      }))
                    }
                  />
                </div>
              </article>
            );
          })}

          <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            {demoMode ? (
              <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm leading-7 text-amber-900">
                <strong className="block">Human Attestation در دمو ثبت نمی‌شود</strong>
                این صفحه فقط تجربه کامل محصول را نشان می‌دهد. برای پذیرش واقعی، معلم واجدصلاحیت باید با هویت واقعی وارد شود و شخصاً attestation را تأیید کند.
              </div>
            ) : (
              <label className="flex items-start gap-3">
                <input
                  type="checkbox"
                  checked={draft.human_attestation}
                  onChange={(event) =>
                    setDraft((current) =>
                      current
                        ? { ...current, human_attestation: event.target.checked }
                        : current,
                    )
                  }
                  className="mt-1 h-5 w-5"
                />
                <span className="text-sm leading-7">
                  تأیید می‌کنم این بسته را شخصاً به‌عنوان معلم واجدصلاحیت ریاضی پایه
                  هشتم بازبینی کرده‌ام و تصمیم‌ها و دلایل ثبت‌شده متعلق به بازبینی
                  انسانی من هستند.
                </span>
              </label>
            )}

            {error && (
              <p className="mt-4 rounded-xl bg-rose-50 p-3 text-sm text-rose-700">
                {error}
              </p>
            )}

            {submissionId && (
              <p className="mt-4 rounded-xl bg-emerald-50 p-3 text-sm font-semibold text-emerald-800">
                ثبت شد: {submissionId}
              </p>
            )}

            <button
              type="button"
              disabled={PREVIEW_MODE || demoMode || loadingBatch}
              onClick={submit}
              className="mt-5 w-full rounded-xl bg-sky-600 px-5 py-3 font-black text-white disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              {demoMode
                ? "دمو کامل است — ثبت واقعی انجام نمی‌شود"
                : `ثبت نهایی بازبینی ${batch.title_fa}`}
            </button>
          </section>
        </section>
      </div>
    </main>
  );
}
