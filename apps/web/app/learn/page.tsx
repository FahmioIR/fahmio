"use client";

import { useEffect, useMemo, useState } from "react";
import { StudentRuntimeNav } from "../student-runtime-nav";
import {
  getOrCreateLearnerIdentity,
  persistLearnerStudentId
} from "../learner-identity";

const API_BASE =
  process.env.NEXT_PUBLIC_LEARNING_ENGINE_URL ?? "http://127.0.0.1:8000";

const PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹";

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

const ARABIC_INDIC_DIGITS = "٠١٢٣٤٥٦٧٨٩";
const MATH_NUMBER_SPLIT =
  /([+\-−]?[0-9۰-۹٠-٩]+(?:[٫.][0-9۰-۹٠-٩]+)?(?:\/[0-9۰-۹٠-٩]+(?:[٫.][0-9۰-۹٠-٩]+)?)?)/g;
const MATH_NUMBER_EXACT =
  /^[+\-−]?[0-9۰-۹٠-٩]+(?:[٫.][0-9۰-۹٠-٩]+)?(?:\/[0-9۰-۹٠-٩]+(?:[٫.][0-9۰-۹٠-٩]+)?)?$/;

function toPersianDigits(value: string | number): string {
  return String(value)
    .replace(/\d/g, (digit) => PERSIAN_DIGITS[Number(digit)])
    .replace(/[٠-٩]/g, (digit) => {
      const index = ARABIC_INDIC_DIGITS.indexOf(digit);
      return index >= 0 ? PERSIAN_DIGITS[index] : digit;
    });
}

function toPersianText(value: string): string {
  return toPersianDigits(value);
}

function normalizeMathNumberToken(token: string): string {
  const isNegative = token.startsWith("-") || token.startsWith("−");
  const hasPlus = token.startsWith("+");
  const unsigned = isNegative || hasPlus ? token.slice(1) : token;
  const localized = toPersianDigits(unsigned);

  if (isNegative) {
    return `−${localized}`;
  }

  if (hasPlus) {
    return `+${localized}`;
  }

  return localized;
}

function renderPersianMathText(value: string) {
  return value.split(MATH_NUMBER_SPLIT).map((part, index) => {
    if (!part) {
      return null;
    }

    if (MATH_NUMBER_EXACT.test(part)) {
      return (
        <bdi
          key={`${index}-${part}`}
          dir="ltr"
          className="math-inline-number"
        >
          {normalizeMathNumberToken(part)}
        </bdi>
      );
    }

    return <span key={`${index}-${part}`}>{toPersianDigits(part)}</span>;
  });
}

function faNumber(value: number): string {
  return new Intl.NumberFormat("fa-IR").format(value);
}

function faPercent(value: number): string {
  return new Intl.NumberFormat("fa-IR", {
    style: "percent",
    maximumFractionDigits: 0
  }).format(value);
}

function masteryLabel(label: string): string {
  const labels: Record<string, string> = {
    LEARNING: "در حال یادگیری",
    AT_RISK: "نیازمند تقویت",
    MASTERED: "مسلط",
    NOT_STARTED: "شروع‌نشده"
  };

  return labels[label] ?? toPersianText(label.replaceAll("_", " "));
}

function reviewLabel(status: string): string {
  const labels: Record<string, string> = {
    "source-aligned": "هم‌تراز با منبع",
    source_aligned: "هم‌تراز با منبع",
    draft: "پیش‌نویس",
    accepted: "تأییدشده",
    pending: "در انتظار بازبینی"
  };

  return labels[status] ?? toPersianText(status.replaceAll("_", " "));
}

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
        : `خطای ${response.status}`;
    throw new Error(toPersianText(detail));
  }

  return payload as T;
}

function MetricCard({
  value,
  label,
  tone
}: {
  value: string;
  label: string;
  tone: "violet" | "emerald" | "slate";
}) {
  const tones = {
    violet: "border-violet-100 bg-violet-50 text-violet-950",
    emerald: "border-emerald-100 bg-emerald-50 text-emerald-950",
    slate: "border-slate-200 bg-slate-950 text-white"
  };

  return (
    <div className={`rounded-2xl border p-4 ${tones[tone]}`}>
      <div className="text-2xl font-black leading-none">{value}</div>
      <div className="mt-2 text-xs font-semibold opacity-70">{label}</div>
    </div>
  );
}

export default function Home() {
  const [studentId, setStudentId] = useState("");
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
      setError("شناسهٔ دانش‌آموز نمی‌تواند خالی باشد.");
      return;
    }

    persistLearnerStudentId(normalized);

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
          ? toPersianText(caught.message)
          : "ارتباط با موتور یادگیری با خطا روبه‌رو شد."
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
          ? toPersianText(caught.message)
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
          ? toPersianText(caught.message)
          : "بازنشانی وضعیت با خطا روبه‌رو شد."
      );
      setBusy(false);
    }
  }

  useEffect(() => {
    const identity = getOrCreateLearnerIdentity();

    setStudentId(identity.studentId);
    void loadStudent(identity.studentId);
  }, []);

  const attemptCount = state?.attempt_count ?? 0;
  const observedSkills = state?.mastery_records.length ?? 0;

  return (
    <main className="min-h-screen bg-[#f5f7fb] text-slate-950">
      <div className="mx-auto max-w-[1380px] px-4 py-5 sm:px-6 sm:py-8 lg:px-8">
        <StudentRuntimeNav current="learn" />
        <header className="rounded-[28px] border border-slate-200/80 bg-white px-5 py-5 shadow-[0_18px_60px_rgba(15,23,42,0.06)] sm:px-7 sm:py-6">
          <div className="flex flex-col gap-6 xl:flex-row xl:items-center xl:justify-between">
            <div className="max-w-3xl">
              <div className="flex flex-wrap items-center gap-2">
                <span className="rounded-full bg-violet-50 px-3 py-1.5 text-xs font-extrabold text-violet-700">
                  مرحلهٔ یادگیری
                </span>
                <span className="rounded-full bg-slate-100 px-3 py-1.5 text-xs font-bold text-slate-600">
                  ریاضی پایهٔ هشتم
                </span>
              </div>

              <div className="mt-4 flex flex-wrap items-baseline gap-x-4 gap-y-1">
                <h1 className="text-3xl font-black tracking-tight text-slate-950 sm:text-4xl">
                  یادگیری قدم‌به‌قدم
                </h1>
                <span className="text-sm font-bold tracking-wide text-slate-400">
                  Fahmio · فهمیو
                </span>
              </div>

              <p className="mt-3 max-w-2xl text-sm font-medium leading-7 text-slate-600 sm:text-base sm:leading-8">
                مسیر یادگیری هر دانش‌آموز را از روی مهارت واقعی، پاسخ تشخیصی و
                سابقهٔ تلاش‌ها دنبال می‌کنیم تا قدم بعدی روشن و قابل توضیح باشد.
              </p>
            </div>

            <div className="grid grid-cols-3 gap-2 sm:min-w-[390px]">
              <MetricCard
                value={faNumber(skillCount)}
                label="مهارت در نقشه"
                tone="slate"
              />
              <MetricCard
                value={faNumber(attemptCount)}
                label="تلاش ثبت‌شده"
                tone="emerald"
              />
              <MetricCard
                value={faNumber(observedSkills)}
                label="مهارت مشاهده‌شده"
                tone="violet"
              />
            </div>
          </div>
        </header>

        <section className="mt-5 rounded-[24px] border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
          <div className="grid gap-3 lg:grid-cols-[1fr_auto_auto] lg:items-end">
            <label className="block">
              <span className="mb-2 block text-xs font-extrabold text-slate-500">
                پروفایل یادگیری
              </span>
              <input
                value={studentId}
                onChange={(event) =>
                  setStudentId(toPersianDigits(event.target.value))
                }
                className="h-12 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 text-sm font-semibold text-slate-800 outline-none transition placeholder:text-slate-400 focus:border-violet-400 focus:bg-white focus:ring-4 focus:ring-violet-100"
                autoComplete="off"
              />
            </label>

            <button
              type="button"
              disabled={busy}
              onClick={() => void loadStudent()}
              className="h-12 rounded-xl bg-violet-600 px-5 text-sm font-extrabold text-white shadow-sm transition hover:bg-violet-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              ادامهٔ مسیر من
            </button>

            <button
              type="button"
              disabled={busy}
              onClick={() => void resetStudent()}
              className="h-12 rounded-xl border border-slate-200 bg-white px-5 text-sm font-extrabold text-slate-600 transition hover:border-slate-300 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
            >
              شروع دوباره
            </button>
          </div>

          {error ? (
            <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-semibold leading-7 text-rose-800">
              {error}
            </div>
          ) : null}
        </section>

        <section className="mt-5 grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_330px]">
          <article className="overflow-hidden rounded-[28px] border border-slate-200 bg-white shadow-[0_18px_60px_rgba(15,23,42,0.05)]">
            {busy && !currentSkill ? (
              <div className="flex min-h-[520px] items-center justify-center p-8 text-center text-sm font-bold text-slate-400">
                در حال آماده‌کردن مسیر یادگیری…
              </div>
            ) : currentSkill && diagnostic ? (
              <>
                <div className="border-b border-slate-100 px-5 py-5 sm:px-7">
                  <div className="flex flex-col gap-5 md:flex-row md:items-start md:justify-between">
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="rounded-full bg-violet-50 px-3 py-1 text-xs font-extrabold text-violet-700">
                          {toPersianText(currentSkill.chapter_id)}
                        </span>
                        <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-bold text-slate-600">
                          سطح {faNumber(currentSkill.difficulty_band)}
                        </span>
                        <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-bold text-amber-700">
                          {reviewLabel(currentSkill.review_status)}
                        </span>
                      </div>

                      <p
                        className="mt-5 text-xs font-bold tracking-wide text-slate-400"
                        dir="ltr"
                      >
                        {toPersianText(currentSkill.id)}
                      </p>
                      <h2 className="mt-2 text-2xl font-black leading-10 text-slate-950 sm:text-3xl">
                        {renderPersianMathText(currentSkill.title_fa)}
                      </h2>
                    </div>

                    <div className="min-w-[180px] rounded-2xl bg-slate-50 p-4">
                      <p className="text-xs font-bold text-slate-400">
                        تسلط فعلی
                      </p>
                      <p className="mt-1 text-2xl font-black text-slate-950">
                        {currentMastery
                          ? faPercent(currentMastery.probability)
                          : "شروع‌نشده"}
                      </p>
                      {currentMastery ? (
                        <p className="mt-1 text-xs font-bold text-violet-600">
                          {masteryLabel(currentMastery.label)}
                        </p>
                      ) : null}
                    </div>
                  </div>

                  <div className="mt-5 flex flex-wrap items-center gap-2 text-xs font-semibold text-slate-500">
                    <span>پیش‌نیاز:</span>
                    {currentSkill.prerequisite_ids.length ? (
                      currentSkill.prerequisite_ids.map((prerequisite) => (
                        <span
                          key={prerequisite}
                          className="rounded-lg bg-slate-100 px-2.5 py-1.5 text-slate-600"
                          dir="ltr"
                        >
                          {toPersianText(prerequisite)}
                        </span>
                      ))
                    ) : (
                      <span className="rounded-lg bg-emerald-50 px-2.5 py-1.5 text-emerald-700">
                        بدون پیش‌نیاز
                      </span>
                    )}
                  </div>
                </div>

                <div className="px-5 py-6 sm:px-7 sm:py-7">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <p className="text-xs font-extrabold text-violet-600">
                        سؤال تشخیصی
                      </p>
                      <h3 className="mt-2 text-xl font-black leading-9 text-slate-950 sm:text-2xl sm:leading-10">
                        {renderPersianMathText(diagnostic.prompt_fa)}
                      </h3>
                    </div>
                    <span
                      className="text-[11px] font-bold text-slate-400"
                      dir="ltr"
                    >
                      {toPersianText(diagnostic.id)}
                    </span>
                  </div>

                  <div className="mt-6 grid gap-3">
                    {diagnostic.options_fa.map((option, index) => {
                      const selected = selectedOption === index;
                      const isCorrectAnswer =
                        result?.correct_option_index === index;
                      const isWrongSelection =
                        Boolean(result) &&
                        !result?.correct &&
                        selectedOption === index;

                      let className =
                        "group flex w-full items-center gap-3 rounded-2xl border px-4 py-4 text-right text-sm font-bold leading-7 transition sm:text-base ";

                      if (result && isCorrectAnswer) {
                        className +=
                          "border-emerald-300 bg-emerald-50 text-emerald-950";
                      } else if (isWrongSelection) {
                        className +=
                          "border-rose-300 bg-rose-50 text-rose-950";
                      } else if (selected) {
                        className +=
                          "border-violet-400 bg-violet-50 text-violet-950 ring-4 ring-violet-100";
                      } else {
                        className +=
                          "border-slate-200 bg-white text-slate-700 hover:border-violet-200 hover:bg-violet-50/40";
                      }

                      return (
                        <button
                          key={`${diagnostic.id}-${index}`}
                          type="button"
                          disabled={Boolean(result) || busy}
                          onClick={() => setSelectedOption(index)}
                          className={className}
                        >
                          <span
                            className={`inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-xl text-xs font-black ${
                              selected || (result && isCorrectAnswer)
                                ? "bg-violet-600 text-white"
                                : isWrongSelection
                                  ? "bg-rose-600 text-white"
                                  : "bg-slate-100 text-slate-500"
                            }`}
                          >
                            {faNumber(index + 1)}
                          </span>
                          <span>{renderPersianMathText(option)}</span>
                        </button>
                      );
                    })}
                  </div>

                  {!result ? (
                    <button
                      type="button"
                      disabled={selectedOption === null || busy}
                      onClick={() => void submitAttempt()}
                      className="mt-6 min-h-12 w-full rounded-2xl bg-slate-950 px-5 py-3.5 text-sm font-black text-white shadow-sm transition hover:bg-violet-700 disabled:cursor-not-allowed disabled:bg-slate-200 disabled:text-slate-400"
                    >
                      {busy ? "در حال ثبت پاسخ…" : "ثبت پاسخ"}
                    </button>
                  ) : (
                    <div className="mt-6 space-y-4">
                      <div
                        className={`rounded-2xl border p-5 ${
                          result.correct
                            ? "border-emerald-200 bg-emerald-50 text-emerald-950"
                            : "border-rose-200 bg-rose-50 text-rose-950"
                        }`}
                      >
                        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                          <div>
                            <p className="text-lg font-black">
                              {result.correct
                                ? "آفرین، پاسخ درست است."
                                : "این بخش به تمرین بیشتری نیاز دارد."}
                            </p>
                            <p className="mt-1 text-sm font-semibold opacity-75">
                              {result.correct
                                ? "این تلاش در سابقهٔ یادگیری ثبت شد."
                                : "سوءبرداشت احتمالی را پایین‌تر می‌بینی."}
                            </p>
                          </div>

                          <div className="flex gap-2">
                            <div className="rounded-xl bg-white/70 px-4 py-2">
                              <span className="block text-[11px] font-bold opacity-60">
                                احتمال تسلط
                              </span>
                              <strong className="text-lg">
                                {faPercent(result.mastery.probability)}
                              </strong>
                            </div>
                            <div className="rounded-xl bg-white/70 px-4 py-2">
                              <span className="block text-[11px] font-bold opacity-60">
                                تلاش روی مهارت
                              </span>
                              <strong className="text-lg">
                                {faNumber(result.mastery.attempt_count)}
                              </strong>
                            </div>
                          </div>
                        </div>

                        <p className="mt-4 text-xs font-extrabold">
                          وضعیت یادگیری: {masteryLabel(result.mastery.label)}
                        </p>
                      </div>

                      {result.misconceptions.length ? (
                        <div className="rounded-2xl border border-amber-200 bg-amber-50 p-5 text-amber-950">
                          <p className="font-black">سوءبرداشت احتمالی</p>
                          {result.misconceptions.map((item) => (
                            <div
                              key={item.id}
                              className="mt-3 border-t border-amber-200/70 pt-3 text-sm leading-7 first:border-0 first:pt-0"
                            >
                              <strong>{renderPersianMathText(item.title_fa)}</strong>
                              <p className="mt-1 text-amber-900/75">
                                {renderPersianMathText(item.observable_pattern_fa)}
                              </p>
                            </div>
                          ))}
                        </div>
                      ) : null}

                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => void continueLearning()}
                        className="min-h-12 w-full rounded-2xl bg-violet-600 px-5 py-3.5 text-sm font-black text-white shadow-sm transition hover:bg-violet-700 disabled:opacity-50"
                      >
                        رفتن به قدم بعدی
                      </button>
                    </div>
                  )}
                </div>
              </>
            ) : (
              <div className="flex min-h-[520px] items-center justify-center p-8 text-center">
                <div>
                  <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-50 text-2xl">
                    ✓
                  </div>
                  <h2 className="mt-4 text-2xl font-black">
                    مسیر فعلی کامل شده است.
                  </h2>
                  <p className="mt-2 text-sm font-medium leading-7 text-slate-500">
                    در این نسخه مهارت آمادهٔ دیگری برای پیشنهاد وجود ندارد.
                  </p>
                </div>
              </div>
            )}
          </article>

          <aside className="space-y-4">
            <div className="rounded-[24px] border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between gap-3">
                <h2 className="font-black text-slate-950">وضعیت یادگیری</h2>
                <span className="h-2.5 w-2.5 rounded-full bg-emerald-400 shadow-[0_0_0_5px_rgba(52,211,153,0.12)]" />
              </div>

              <dl className="mt-5 space-y-4">
                <div className="flex items-center justify-between gap-4">
                  <dt className="text-sm font-semibold text-slate-500">
                    کل تلاش‌ها
                  </dt>
                  <dd className="text-lg font-black text-slate-950">
                    {faNumber(attemptCount)}
                  </dd>
                </div>
                <div className="h-px bg-slate-100" />
                <div className="flex items-center justify-between gap-4">
                  <dt className="text-sm font-semibold text-slate-500">
                    مهارت‌های مشاهده‌شده
                  </dt>
                  <dd className="text-lg font-black text-slate-950">
                    {faNumber(observedSkills)}
                  </dd>
                </div>
                <div className="h-px bg-slate-100" />
                <div className="flex items-center justify-between gap-4">
                  <dt className="text-sm font-semibold text-slate-500">
                    تسلط مهارت جاری
                  </dt>
                  <dd className="text-lg font-black text-slate-950">
                    {currentMastery
                      ? faPercent(currentMastery.probability)
                      : "شروع‌نشده"}
                  </dd>
                </div>
              </dl>
            </div>

            <div className="rounded-[24px] border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="font-black text-slate-950">
                قدم بعدی چگونه انتخاب می‌شود؟
              </h2>
              <div className="mt-5 space-y-4">
                {[
                  ["۱", "تقویت ضعف", "مهارت‌های نیازمند تقویت در اولویت‌اند."],
                  [
                    "۲",
                    "رعایت پیش‌نیاز",
                    "مهارت جدید وقتی پیشنهاد می‌شود که پیش‌نیازهایش آماده باشند."
                  ],
                  [
                    "۳",
                    "حفظ سابقه",
                    "وضعیت یادگیری بین درخواست‌ها به‌صورت محلی ذخیره می‌شود."
                  ]
                ].map(([number, title, description]) => (
                  <div key={number} className="flex gap-3">
                    <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-violet-50 text-xs font-black text-violet-700">
                      {number}
                    </span>
                    <div>
                      <p className="text-sm font-extrabold text-slate-800">
                        {title}
                      </p>
                      <p className="mt-1 text-xs font-medium leading-6 text-slate-500">
                        {description}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-[24px] border border-amber-100 bg-amber-50/70 p-5">
              <p className="text-xs font-extrabold text-amber-700">
                وضعیت محتوای آموزشی
              </p>
              <p className="mt-2 text-sm font-bold leading-7 text-amber-950">
                مهارت‌ها با منبع رسمی هم‌تراز شده‌اند؛ تأیید نهایی معلم هنوز
                انجام نشده است.
              </p>
            </div>

            <div className="rounded-[24px] bg-slate-950 p-5 text-white">
              <p className="text-xs font-extrabold text-violet-300">
                مرز این نسخه
              </p>
              <p className="mt-2 text-sm font-semibold leading-7 text-slate-300">
                مدل تسلط هنوز یک خط پایهٔ شفاف و قابل ممیزی است. مدل
                کالیبره‌شده در مرحلهٔ بعدی توسعه می‌آید و مدل زبانی منبع حقیقت
                برنامهٔ درسی یا تسلط نیست.
              </p>
            </div>
          </aside>
        </section>
      </div>
    </main>
  );
}
