"use client";

import { useEffect, useMemo, useState } from "react";

const API_BASE =
  process.env.NEXT_PUBLIC_LEARNING_ENGINE_URL ?? "http://127.0.0.1:8000";

type Skill = {
  id: string;
  chapter_id: string;
  title_fa: string;
  prerequisite_ids: string[];
  difficulty_band: number;
  review_status: string;
};

type Diagnostic = {
  id: string;
  skill_ids: string[];
  prompt_fa: string;
  options_fa: string[];
  misconception_ids: string[];
  authorship: string;
  review_status: string;
};

type MasteryRecord = {
  student_id: string;
  skill_id: string;
  probability: number;
  confidence: number;
  label: string;
  attempt_count: number;
  updated_at: string;
};

type StudentState = {
  student_id: string;
  attempt_count: number;
  mastery_records: MasteryRecord[];
  next_skill: Skill | null;
};

type SkillListResponse = {
  count: number;
  total_source_aligned_skills: number;
  skills: Skill[];
};

type Misconception = {
  id: string;
  title_fa: string;
  observable_pattern_fa: string;
};

type AttemptResponse = {
  correct: boolean;
  correct_option_index: number;
  mastery: {
    student_id: string;
    skill_id: string;
    previous_probability: number;
    probability: number;
    confidence: number;
    label: string;
    attempt_count: number;
    algorithm_version: string;
  };
  misconceptions: Misconception[];
  next_skill: Skill | null;
};

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {})
    }
  });

  const payload = await response.json().catch(() => null);

  if (!response.ok) {
    const detail =
      payload && typeof payload.detail === "string"
        ? payload.detail
        : `HTTP ${response.status}`;
    throw new Error(detail);
  }

  return payload as T;
}

function percent(value: number): string {
  return `${Math.round(value * 100)}٪`;
}

export default function Home() {
  const [studentId, setStudentId] = useState("demo-student-001");
  const [skillCount, setSkillCount] = useState(0);
  const [state, setState] = useState<StudentState | null>(null);
  const [currentSkill, setCurrentSkill] = useState<Skill | null>(null);
  const [diagnostic, setDiagnostic] = useState<Diagnostic | null>(null);
  const [selectedOption, setSelectedOption] = useState<number | null>(null);
  const [result, setResult] = useState<AttemptResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const currentMastery = useMemo(() => {
    if (!state || !currentSkill) {
      return null;
    }

    return (
      state.mastery_records.find(
        (record) => record.skill_id === currentSkill.id
      ) ?? null
    );
  }, [state, currentSkill]);

  async function loadStudent(targetStudentId = studentId) {
    const normalized = targetStudentId.trim();

    if (!normalized) {
      setError("شناسه دانش‌آموز نمی‌تواند خالی باشد.");
      return;
    }

    setBusy(true);
    setError(null);
    setSelectedOption(null);
    setResult(null);

    try {
      const [skills, studentState] = await Promise.all([
        api<SkillListResponse>("/v1/skills?limit=100"),
        api<StudentState>(
          `/v1/students/${encodeURIComponent(normalized)}/state`
        )
      ]);

      setSkillCount(skills.total_source_aligned_skills);
      setState(studentState);
      setCurrentSkill(studentState.next_skill);

      if (studentState.next_skill) {
        const nextDiagnostic = await api<Diagnostic>(
          `/v1/skills/${encodeURIComponent(
            studentState.next_skill.id
          )}/diagnostic`
        );
        setDiagnostic(nextDiagnostic);
      } else {
        setDiagnostic(null);
      }
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "خطای ناشناخته در ارتباط با Learning Engine"
      );
    } finally {
      setBusy(false);
    }
  }

  async function submitAttempt() {
    if (!diagnostic || selectedOption === null) {
      return;
    }

    setBusy(true);
    setError(null);

    try {
      const attempt = await api<AttemptResponse>(
        "/v1/diagnostics/attempt",
        {
          method: "POST",
          body: JSON.stringify({
            student_id: studentId.trim(),
            diagnostic_id: diagnostic.id,
            selected_option_index: selectedOption
          })
        }
      );

      setResult(attempt);

      const refreshed = await api<StudentState>(
        `/v1/students/${encodeURIComponent(studentId.trim())}/state`
      );
      setState(refreshed);
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "ثبت پاسخ با خطا روبه‌رو شد."
      );
    } finally {
      setBusy(false);
    }
  }

  async function continueLearning() {
    await loadStudent(studentId);
  }

  async function resetStudent() {
    const normalized = studentId.trim();
    if (!normalized) {
      return;
    }

    setBusy(true);
    setError(null);

    try {
      await api<{ student_id: string; status: "reset" }>(
        `/v1/students/${encodeURIComponent(normalized)}/state`,
        { method: "DELETE" }
      );
      await loadStudent(normalized);
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "بازنشانی وضعیت با خطا روبه‌رو شد."
      );
      setBusy(false);
    }
  }

  useEffect(() => {
    void loadStudent("demo-student-001");
  }, []);

  return (
    <main className="min-h-screen bg-[radial-gradient(circle_at_top_right,_#e0f2fe,_transparent_34%),linear-gradient(180deg,#f8fafc_0%,#eef2ff_100%)] px-4 py-8 text-slate-900 sm:px-6 lg:px-8">
      <div className="mx-auto flex max-w-6xl flex-col gap-6">
        <header className="overflow-hidden rounded-3xl border border-white/80 bg-white/90 p-6 shadow-xl shadow-slate-200/60 backdrop-blur sm:p-8">
          <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
            <div className="space-y-3">
              <div className="inline-flex rounded-full bg-indigo-50 px-3 py-1 text-xs font-bold text-indigo-700">
                M1.2.1 · Student Runtime Demo
              </div>
              <h1 className="text-3xl font-black tracking-tight sm:text-5xl">
                AI Learning Twin
              </h1>
              <p className="max-w-3xl text-base leading-8 text-slate-600 sm:text-lg">
                اولین برش عمودی قابل‌تست: مهارت واقعی، سؤال تشخیصی، ثبت
                تلاش، به‌روزرسانی تسلط و پیشنهاد قدم بعدی یادگیری.
              </p>
              <p className="text-sm text-amber-700">
                مهارت‌ها فعلاً source-aligned هستند و بازبینی معلم هنوز
                در انتظار است؛ این صفحه ادعای accepted بودن آن‌ها را ندارد.
              </p>
            </div>

            <div className="grid grid-cols-3 gap-2 text-center sm:min-w-[360px]">
              <div className="rounded-2xl bg-slate-950 p-4 text-white">
                <div className="text-2xl font-black">{skillCount || "—"}</div>
                <div className="mt-1 text-xs text-slate-300">مهارت واقعی</div>
              </div>
              <div className="rounded-2xl bg-emerald-50 p-4 text-emerald-950">
                <div className="text-2xl font-black">
                  {state?.attempt_count ?? 0}
                </div>
                <div className="mt-1 text-xs text-emerald-700">تلاش ثبت‌شده</div>
              </div>
              <div className="rounded-2xl bg-indigo-50 p-4 text-indigo-950">
                <div className="text-2xl font-black">
                  {state?.mastery_records.length ?? 0}
                </div>
                <div className="mt-1 text-xs text-indigo-700">مهارت مشاهده‌شده</div>
              </div>
            </div>
          </div>
        </header>

        <section className="rounded-3xl border bg-white p-5 shadow-sm sm:p-6">
          <div className="grid gap-4 lg:grid-cols-[1fr_auto_auto] lg:items-end">
            <label className="space-y-2">
              <span className="text-sm font-bold text-slate-700">
                شناسه دانش‌آموز آزمایشی
              </span>
              <input
                value={studentId}
                onChange={(event) => setStudentId(event.target.value)}
                className="w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-left outline-none ring-indigo-500 transition focus:ring-2"
                dir="ltr"
              />
            </label>

            <button
              type="button"
              disabled={busy}
              onClick={() => void loadStudent()}
              className="rounded-2xl bg-indigo-600 px-5 py-3 font-bold text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              بارگذاری وضعیت
            </button>

            <button
              type="button"
              disabled={busy}
              onClick={() => void resetStudent()}
              className="rounded-2xl border border-slate-300 px-5 py-3 font-bold text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
            >
              شروع دوباره
            </button>
          </div>

          {error ? (
            <div className="mt-4 rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm leading-7 text-rose-800">
              <strong>ارتباط با Learning Engine برقرار نشد:</strong>{" "}
              {error}
            </div>
          ) : null}
        </section>

        <section className="grid gap-6 lg:grid-cols-[1.35fr_.65fr]">
          <article className="rounded-3xl border bg-white p-5 shadow-sm sm:p-7">
            {busy && !currentSkill ? (
              <div className="py-16 text-center text-slate-500">
                در حال بارگذاری مسیر یادگیری…
              </div>
            ) : currentSkill && diagnostic ? (
              <div className="space-y-6">
                <div className="space-y-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-bold text-indigo-700">
                      {currentSkill.chapter_id}
                    </span>
                    <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-bold text-slate-600">
                      سطح {currentSkill.difficulty_band}
                    </span>
                    <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-bold text-amber-700">
                      {currentSkill.review_status}
                    </span>
                  </div>

                  <div>
                    <p className="text-xs font-semibold text-slate-500" dir="ltr">
                      {currentSkill.id}
                    </p>
                    <h2 className="mt-2 text-2xl font-black">
                      {currentSkill.title_fa}
                    </h2>
                  </div>

                  <div className="flex flex-wrap gap-2 text-xs text-slate-600">
                    <span className="font-bold">پیش‌نیازها:</span>
                    {currentSkill.prerequisite_ids.length ? (
                      currentSkill.prerequisite_ids.map((prerequisite) => (
                        <span
                          key={prerequisite}
                          className="rounded-lg bg-slate-100 px-2 py-1"
                          dir="ltr"
                        >
                          {prerequisite}
                        </span>
                      ))
                    ) : (
                      <span>بدون پیش‌نیاز</span>
                    )}
                  </div>
                </div>

                <div className="rounded-3xl bg-slate-950 p-5 text-white sm:p-6">
                  <div className="mb-4 flex items-center justify-between gap-4">
                    <span className="text-xs font-bold text-slate-400">
                      سؤال تشخیصی مستقل
                    </span>
                    <span className="text-xs text-slate-400" dir="ltr">
                      {diagnostic.id}
                    </span>
                  </div>

                  <h3 className="text-xl font-bold leading-9">
                    {diagnostic.prompt_fa}
                  </h3>

                  <div className="mt-5 grid gap-3">
                    {diagnostic.options_fa.map((option, index) => {
                      const selected = selectedOption === index;
                      const isCorrectAnswer =
                        result?.correct_option_index === index;
                      const isWrongSelection =
                        result &&
                        !result.correct &&
                        selectedOption === index;

                      let className =
                        "w-full rounded-2xl border px-4 py-3 text-right transition ";

                      if (result && isCorrectAnswer) {
                        className +=
                          "border-emerald-400 bg-emerald-400/15 text-emerald-100";
                      } else if (isWrongSelection) {
                        className +=
                          "border-rose-400 bg-rose-400/15 text-rose-100";
                      } else if (selected) {
                        className +=
                          "border-indigo-400 bg-indigo-400/15 text-white";
                      } else {
                        className +=
                          "border-slate-700 bg-slate-900 text-slate-200 hover:border-slate-500";
                      }

                      return (
                        <button
                          key={`${diagnostic.id}-${index}`}
                          type="button"
                          disabled={Boolean(result) || busy}
                          onClick={() => setSelectedOption(index)}
                          className={className}
                        >
                          <span className="ml-2 inline-flex h-7 w-7 items-center justify-center rounded-full bg-white/10 text-xs font-bold">
                            {index + 1}
                          </span>
                          {option}
                        </button>
                      );
                    })}
                  </div>

                  {!result ? (
                    <button
                      type="button"
                      disabled={selectedOption === null || busy}
                      onClick={() => void submitAttempt()}
                      className="mt-5 w-full rounded-2xl bg-white px-5 py-3 font-black text-slate-950 transition hover:bg-indigo-50 disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      ثبت پاسخ و به‌روزرسانی تسلط
                    </button>
                  ) : (
                    <div className="mt-5 space-y-4">
                      <div
                        className={`rounded-2xl p-4 ${
                          result.correct
                            ? "bg-emerald-400/15 text-emerald-100"
                            : "bg-rose-400/15 text-rose-100"
                        }`}
                      >
                        <p className="font-black">
                          {result.correct
                            ? "پاسخ درست بود."
                            : "این پاسخ نیاز به بازآموزی دارد."}
                        </p>
                        <p className="mt-2 text-sm leading-7">
                          احتمال تسلط:{" "}
                          <strong>{percent(result.mastery.probability)}</strong>
                          {" · "}
                          وضعیت: <strong>{result.mastery.label}</strong>
                          {" · "}
                          تلاش روی این مهارت:{" "}
                          <strong>{result.mastery.attempt_count}</strong>
                        </p>
                      </div>

                      {result.misconceptions.length ? (
                        <div className="rounded-2xl bg-amber-300/10 p-4 text-amber-100">
                          <p className="font-black">سوءبرداشت محتمل</p>
                          {result.misconceptions.map((item) => (
                            <div key={item.id} className="mt-2 text-sm leading-7">
                              <strong>{item.title_fa}</strong>
                              <p className="text-amber-100/80">
                                {item.observable_pattern_fa}
                              </p>
                            </div>
                          ))}
                        </div>
                      ) : null}

                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => void continueLearning()}
                        className="w-full rounded-2xl bg-indigo-500 px-5 py-3 font-black text-white transition hover:bg-indigo-400"
                      >
                        رفتن به قدم بعدی
                      </button>
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <div className="py-16 text-center">
                <h2 className="text-2xl font-black">مسیر فعلی کامل شده است.</h2>
                <p className="mt-3 text-slate-600">
                  در این vertical slice مهارت آماده دیگری برای پیشنهاد وجود ندارد.
                </p>
              </div>
            )}
          </article>

          <aside className="space-y-4">
            <div className="rounded-3xl border bg-white p-5 shadow-sm">
              <h2 className="font-black">Student State</h2>
              <div className="mt-4 space-y-3 text-sm">
                <div className="flex justify-between gap-4">
                  <span className="text-slate-500">کل تلاش‌ها</span>
                  <strong>{state?.attempt_count ?? 0}</strong>
                </div>
                <div className="flex justify-between gap-4">
                  <span className="text-slate-500">مهارت‌های مشاهده‌شده</span>
                  <strong>{state?.mastery_records.length ?? 0}</strong>
                </div>
                <div className="flex justify-between gap-4">
                  <span className="text-slate-500">تسلط مهارت جاری</span>
                  <strong>
                    {currentMastery
                      ? percent(currentMastery.probability)
                      : "شروع نشده"}
                  </strong>
                </div>
              </div>
            </div>

            <div className="rounded-3xl border bg-white p-5 shadow-sm">
              <h2 className="font-black">قدم بعدی چگونه انتخاب می‌شود؟</h2>
              <ol className="mt-4 space-y-3 text-sm leading-7 text-slate-600">
                <li>۱. ابتدا مهارت‌های در معرض خطر تقویت می‌شوند.</li>
                <li>۲. سپس مهارت جدیدی انتخاب می‌شود که پیش‌نیازهایش آماده‌اند.</li>
                <li>۳. وضعیت بین درخواست‌ها در SQLite محلی ذخیره می‌شود.</li>
              </ol>
            </div>

            <div className="rounded-3xl border border-indigo-100 bg-indigo-50 p-5">
              <h2 className="font-black text-indigo-950">مرز این نسخه</h2>
              <p className="mt-3 text-sm leading-7 text-indigo-900/80">
                الگوریتم تسلط هنوز baseline قطعی و قابل ممیزی است. مدل
                کالیبره‌شده BKT/item-calibrated در M2 می‌آید؛ LLM منبع حقیقت
                تسلط یا curriculum نیست.
              </p>
            </div>
          </aside>
        </section>
      </div>
    </main>
  );
}
