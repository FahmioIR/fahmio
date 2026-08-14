"use client";

import { useEffect, useMemo, useState } from "react";

const API_BASE =
  process.env.NEXT_PUBLIC_LEARNING_ENGINE_URL ?? "http://127.0.0.1:8000";
const PREVIEW_MODE =
  process.env.NEXT_PUBLIC_TEACHER_REVIEW_PREVIEW === "1";

const PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
const CHECKLIST = [
  ["source_alignment", "هم‌ترازی با منبع"],
  ["atomic_granularity", "اتمی بودن مهارت"],
  ["prerequisite_logic", "منطق پیش‌نیاز"],
  ["mastery_evidence", "شاهد تسلط"],
  ["misconception_mapping", "نگاشت بدفهمی"],
  ["diagnostic_clarity", "شفافیت سؤال تشخیصی"],
  ["age_appropriate_language", "زبان مناسب پایه هشتم"],
] as const;

type ChecklistKey = (typeof CHECKLIST)[number][0];
type Decision = "accept" | "revise" | "reject" | null;

type Skill = {
  id: string;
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

type Batch = {
  batch_id: string;
  chapter_id: string;
  skills: Skill[];
  diagnostics: Diagnostic[];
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

function demoBatch(): Batch {
  const skills = Array.from({ length: 20 }, (_, index) => ({
    id: `DEMO-SKILL-${String(index + 1).padStart(3, "0")}`,
    title_fa: `مهارت نمونه ${faNumber(index + 1)}`,
    description_fa:
      "این محتوای نمایشی فقط برای بررسی ظاهر و تجربه کاربری پنل است و جزو محتوای واقعی برنامه درسی نیست.",
    prerequisite_ids: index === 0 ? [] : [`DEMO-SKILL-${String(index).padStart(3, "0")}`],
    mastery_evidence: ["دانش‌آموز بتواند مفهوم را با یک مثال توضیح دهد."],
    misconception_ids: [`DEMO-MIS-${String(index + 1).padStart(3, "0")}`],
  }));

  const diagnostics = skills.map((skill, index) => ({
    id: `DEMO-DIAG-${String(index + 1).padStart(3, "0")}`,
    skill_ids: [skill.id],
    prompt_fa: `سؤال نمایشی ${faNumber(index + 1)} برای بررسی رابط کاربری`,
    options_fa: ["گزینه نمونه الف", "گزینه نمونه ب", "گزینه نمونه پ", "گزینه نمونه ت"],
    correct_option_index: 1,
    misconception_ids: [`DEMO-MIS-${String(index + 1).padStart(3, "0")}`],
  }));

  return {
    batch_id: "CH01-BATCH-01-DEMO",
    chapter_id: "IR-MATH-G8-CH-01",
    skills,
    diagnostics,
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
  return (
    <div className="grid gap-2 sm:grid-cols-2">
      {CHECKLIST.map(([key, label]) => (
        <div
          key={key}
          className="flex items-center justify-between gap-3 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2"
        >
          <span className="text-sm text-slate-700">{label}</span>
          <div className="flex gap-1">
            <button
              type="button"
              onClick={() => onChange(key, true)}
              className={`rounded-lg px-2 py-1 text-xs font-bold ${
                value[key] === true
                  ? "bg-emerald-600 text-white"
                  : "bg-white text-slate-500"
              }`}
            >
              بله
            </button>
            <button
              type="button"
              onClick={() => onChange(key, false)}
              className={`rounded-lg px-2 py-1 text-xs font-bold ${
                value[key] === false
                  ? "bg-rose-600 text-white"
                  : "bg-white text-slate-500"
              }`}
            >
              خیر
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}

export default function TeacherReviewPage() {
  const [reviewerId, setReviewerId] = useState("");
  const [reviewerName, setReviewerName] = useState("");
  const [evidenceKind, setEvidenceKind] = useState("teaching_credential");
  const [evidenceReference, setEvidenceReference] = useState("");
  const [accessCode, setAccessCode] = useState("");
  const [token, setToken] = useState("");
  const [reviewer, setReviewer] = useState<Reviewer | null>(() =>
    PREVIEW_MODE
      ? {
          reviewer_id: "preview-teacher",
          reviewer_name: "معلم نمایشی",
          reviewer_role: "grade_8_mathematics_teacher",
          qualification_evidence: {
            kind: "teaching_credential",
            reference: "PREVIEW-ONLY",
          },
        }
      : null,
  );
  const [batch, setBatch] = useState<Batch | null>(() =>
    PREVIEW_MODE ? demoBatch() : null,
  );
  const [draft, setDraft] = useState<Draft | null>(() => {
    if (!PREVIEW_MODE) return null;
    return emptyDraft(demoBatch());
  });
  const [tab, setTab] = useState<"skills" | "diagnostics">("skills");
  const [status, setStatus] = useState(
    PREVIEW_MODE
      ? "حالت پیش‌نمایش آنلاین — ارسال غیرفعال است"
      : "آماده",
  );
  const [error, setError] = useState("");
  const [submissionId, setSubmissionId] = useState("");


  useEffect(() => {
    if (PREVIEW_MODE || !token || !draft || !batch) return;

    const timer = window.setTimeout(async () => {
      setStatus("در حال ذخیره خودکار…");

      try {
        const response = await fetch(`${API_BASE}/v1/teacher-review/drafts/ch01`, {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify(draft),
        });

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
  }, [batch, draft, token]);

  const progress = useMemo(() => {
    if (!draft) return { done: 0, total: 40 };

    const items = [...draft.skill_decisions, ...draft.diagnostic_decisions];
    const done = items.filter(
      (item) =>
        item.decision !== null &&
        item.rationale.trim().length >= 8 &&
        Object.values(item.checklist).every((value) => value !== null),
    ).length;

    return { done, total: items.length };
  }, [draft]);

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

      const auth = { Authorization: `Bearer ${sessionToken}` };
      const [batchResponse, draftResponse] = await Promise.all([
        fetch(`${API_BASE}/v1/teacher-review/batches/ch01`, { headers: auth }),
        fetch(`${API_BASE}/v1/teacher-review/drafts/ch01`, { headers: auth }),
      ]);

      if (!batchResponse.ok || !draftResponse.ok) {
        throw new Error("دریافت بسته بازبینی از سرور ناموفق بود.");
      }

      const batchPayload = await batchResponse.json();
      const draftPayload = await draftResponse.json();

      setBatch(batchPayload);
      setDraft(draftPayload.draft);
      setStatus("ورود موفق — ذخیره خودکار فعال است");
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
    if (!draft || !token || PREVIEW_MODE) return;

    setError("");
    setStatus("در حال ثبت بازبینی انسانی…");

    try {
      const response = await fetch(`${API_BASE}/v1/teacher-review/submit/ch01`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(draft),
      });

      const payload = await response.json();

      if (!response.ok) {
        throw new Error(payload.detail ?? "ثبت نهایی بازبینی ناموفق بود.");
      }

      setSubmissionId(payload.submission_id);
      setStatus("بازبینی ثبت شد و منتظر چرخه پذیرش GitHub است");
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
              AI Learning Twin · M1.5
            </p>
            <h1 className="text-3xl font-black sm:text-4xl">
              پنل بازبینی معلم ریاضی پایه هشتم
            </h1>
            <p className="mt-4 leading-8 text-slate-300">
              برای ورود، هویت حرفه‌ای و مرجع صلاحیت خود را ثبت کنید. نقش
              بازبین توسط سرور روی معلم ریاضی پایه هشتم قفل می‌شود.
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
              ورود به بازبینی فصل اول
            </button>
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

  const items =
    tab === "skills" ? batch.skills : batch.diagnostics;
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
                M1.5 · Teacher Review Portal
              </span>
              {PREVIEW_MODE && (
                <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-bold text-amber-800">
                  پیش‌نمایش آنلاین · داده نمونه · ارسال غیرفعال
                </span>
              )}
            </div>
            <h1 className="text-2xl font-black sm:text-3xl">
              بازبینی ریاضی هشتم · فصل اول
            </h1>
            <p className="mt-2 text-sm text-slate-500">
              {reviewer.reviewer_name} · {reviewer.reviewer_id}
            </p>
          </div>

          <div className="grid grid-cols-3 gap-2 text-center">
            <div className="rounded-2xl bg-slate-950 px-4 py-3 text-white">
              <strong className="block text-xl">{faNumber(batch.skills.length)}</strong>
              <span className="text-xs text-slate-300">مهارت</span>
            </div>
            <div className="rounded-2xl bg-white px-4 py-3 ring-1 ring-slate-200">
              <strong className="block text-xl">{faNumber(batch.diagnostics.length)}</strong>
              <span className="text-xs text-slate-500">سؤال</span>
            </div>
            <div className="rounded-2xl bg-emerald-50 px-4 py-3 text-emerald-900 ring-1 ring-emerald-200">
              <strong className="block text-xl">{faNumber(progress.done)}</strong>
              <span className="text-xs">کامل‌شده</span>
            </div>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-6 sm:px-8 lg:grid-cols-[280px_1fr]">
        <aside className="h-fit space-y-4 lg:sticky lg:top-6">
          <section className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
            <p className="text-xs font-bold text-slate-400">وضعیت</p>
            <p className="mt-2 text-sm font-semibold leading-6">{status}</p>
            <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-sky-600 transition-all"
                style={{ width: `${(progress.done / progress.total) * 100}%` }}
              />
            </div>
            <p className="mt-2 text-xs text-slate-500">
              {faNumber(progress.done)} از {faNumber(progress.total)} مورد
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
            <strong className="block text-slate-900">قانون پذیرش</strong>
            تصمیم «تأیید» فقط وقتی معتبر است که هر هفت معیار بازبینی مثبت باشند.
            ثبت آنلاین فقط یک review record می‌سازد و به‌تنهایی curriculum را accepted
            نمی‌کند.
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
                تأیید می‌کنم این بازبینی را شخصاً به‌عنوان معلم واجدصلاحیت ریاضی
                پایه هشتم انجام داده‌ام و تصمیم‌ها و دلایل ثبت‌شده متعلق به بازبینی
                انسانی من هستند.
              </span>
            </label>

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
              disabled={PREVIEW_MODE}
              onClick={submit}
              className="mt-5 w-full rounded-xl bg-sky-600 px-5 py-3 font-black text-white disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              {PREVIEW_MODE
                ? "ارسال در پیش‌نمایش غیرفعال است"
                : "ثبت نهایی بازبینی انسانی"}
            </button>
          </section>
        </section>
      </div>
    </main>
  );
}
