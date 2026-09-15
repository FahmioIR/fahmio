"use client";

import { useEffect, useMemo, useState } from "react";
import { StudentRuntimeNav } from "../student-runtime-nav";
import {
  getOrCreateLearnerIdentity,
  persistLearnerPracticeSession
} from "../learner-identity";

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

type SkillListResponse = {
  count: number;
  total_source_aligned_skills: number;
  skills: Skill[];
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

type Diagnostic = {
  id: string;
  skill_ids: string[];
  prompt_fa: string;
  options_fa: string[];
  misconception_ids: string[];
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
  misconceptions: Array<{
    id: string;
    title_fa: string;
    observable_pattern_fa: string;
  }>;
  next_skill: Skill | null;
};

type PracticeSession = {
  runtime_version: string;
  runtime_mode: string;
  persistence_backend: string;
  session_id: string;
  learner_pseudonym: string;
  version: number;
  status: string;
  session_target_skill_id: string;
  mastery_probability: number;
  confidence: number;
  prerequisite_gaps: string[];
  active_misconception_ids: string[];
  consecutive_incorrect: number;
  consecutive_correct: number;
  successful_retrievals: number;
  next_review_due_at: string | null;
  action_type: string;
  action_target_skill_id: string;
  reason_code: string;
  policy_version: string;
  production_eligible: false;
  high_stakes_eligible: false;
  eligibility_reason: string;
};

type PracticeItemResolution = {
  resolver_version: string;
  action_type: string;
  target_skill_id: string;
  practice_item_id: string;
  candidate_count: number;
  distinct_variant_available: boolean;
  authored_hint_available: boolean;
  resolution_mode: string;
  fallback_reason: string | null;
  production_eligible: false;
  high_stakes_eligible: false;
};

const actionLabels: Record<string, string> = {
  PREREQUISITE_REMEDIATION: "مرور پیش‌نیاز",
  HINT: "راهنمایی مرحله‌ای",
  SPACED_REVIEW: "مرور فاصله‌دار",
  HARDER_ITEM: "تمرین دشوارتر",
  PARALLEL_ITEM: "تمرین هم‌سطح"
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

function token(prefix: string): string {
  return `${prefix}_${crypto.randomUUID().replaceAll("-", "")}`;
}

const PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹";

function faNumber(value: number | string): string {
  return String(value)
    .replace(/[0-9]/g, (digit) => PERSIAN_DIGITS[Number(digit)])
    .replace(".", "٫");
}

function faText(value: string): string {
  return value.replace(/[0-9]/g, (digit) => PERSIAN_DIGITS[Number(digit)]);
}

function percent(value: number): string {
  return `${faNumber(Math.round(value * 100))}٪`;
}

function persistenceLabel(value: string): string {
  const normalized = value.toLowerCase();

  if (normalized.includes("postgres")) {
    return "پستگرس‌کیوال";
  }

  if (normalized === "memory") {
    return "حافظه";
  }

  return "ذخیره‌سازی پیکربندی‌شده";
}

function reasonLabel(value: string): string {
  const labels: Record<string, string> = {
    prerequisite_gap: "شکاف پیش‌نیاز",
    low_mastery: "تسلط پایین",
    spaced_review_due: "زمان مرور فاصله‌دار",
    harder_item: "نیاز به تمرین دشوارتر",
    parallel_item: "نیاز به تمرین هم‌سطح",
    hint: "نیاز به راهنمایی"
  };

  return labels[value] ?? "بر اساس سیاست تطبیقی";
}

function resolutionModeLabel(value: string): string {
  const labels: Record<string, string> = {
    direct: "مستقیم",
    catalog: "کاتالوگ",
    fallback: "جایگزین",
    same_item: "همان آیتم",
    distinct_variant: "گونهٔ متفاوت",
    authored: "تألیفی"
  };

  return labels[value] ?? "حل‌شده";
}

function fallbackLabel(value: string): string {
  const labels: Record<string, string> = {
    no_distinct_variant: "گونهٔ متفاوتی موجود نیست",
    no_authored_hint: "راهنمای تألیفی موجود نیست",
    no_candidate: "آیتم نامزد موجود نیست"
  };

  return labels[value] ?? "محدودیت کاتالوگ";
}

export default function PracticePage() {
  const [studentId, setStudentId] = useState("");
  const [learnerPseudonym, setLearnerPseudonym] = useState("");
  const [skills, setSkills] = useState<Skill[]>([]);
  const [selectedSkillId, setSelectedSkillId] = useState("");
  const [session, setSession] = useState<PracticeSession | null>(null);
  const [diagnostic, setDiagnostic] = useState<Diagnostic | null>(null);
  const [selectedOption, setSelectedOption] = useState<number | null>(null);
  const [attempt, setAttempt] = useState<AttemptResponse | null>(null);
  const [resolution, setResolution] =
    useState<PracticeItemResolution | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const selectedSkill = useMemo(
    () => skills.find((skill) => skill.id === selectedSkillId) ?? null,
    [skills, selectedSkillId]
  );

  async function loadSkills() {
    setBusy(true);
    setError(null);

    try {
      const payload = await api<SkillListResponse>("/v1/skills?limit=100");
      setSkills(payload.skills);
      setSelectedSkillId((current) => current || payload.skills[0]?.id || "");
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "بارگذاری مهارت‌ها با خطا روبه‌رو شد."
      );
    } finally {
      setBusy(false);
    }
  }

  async function loadDiagnostic(skillId: string): Promise<Diagnostic> {
    const payload = await api<Diagnostic>(
      `/v1/skills/${encodeURIComponent(skillId)}/diagnostic`
    );
    setDiagnostic(payload);
    setSelectedOption(null);
    setAttempt(null);
    return payload;
  }

  async function resolveRecommendedItem(
    currentSession: PracticeSession,
    currentPracticeItemId?: string
  ): Promise<PracticeItemResolution> {
    const payload = await api<PracticeItemResolution>(
      "/v1/adaptive-practice/resolve-item",
      {
        method: "POST",
        body: JSON.stringify({
          action_type: currentSession.action_type,
          target_skill_id: currentSession.action_target_skill_id,
          current_practice_item_id: currentPracticeItemId ?? null,
          synthetic: true
        })
      }
    );

    setResolution(payload);
    return payload;
  }

  async function startPractice(skillId = selectedSkillId) {
    if (!skillId || !studentId || !learnerPseudonym) {
      return;
    }

    setBusy(true);
    setError(null);
    setSelectedOption(null);
    setAttempt(null);
    setResolution(null);

    try {
      const studentState = await api<StudentState>(
        `/v1/students/${encodeURIComponent(studentId)}/state`
      );

      const skill = skills.find((item) => item.id === skillId);
      const mastery =
        studentState.mastery_records.find(
          (record) => record.skill_id === skillId
        ) ?? null;

      const masteryBySkill = new Map(
        studentState.mastery_records.map((record) => [
          record.skill_id,
          record.probability
        ])
      );

      const prerequisiteGaps =
        skill?.prerequisite_ids.filter(
          (prerequisiteId) =>
            (masteryBySkill.get(prerequisiteId) ?? 0.5) < 0.6
        ) ?? [];

      const created = await api<PracticeSession>(
        "/v1/adaptive-practice/sessions",
        {
          method: "POST",
          body: JSON.stringify({
            session_id: token("ses"),
            learner_pseudonym: learnerPseudonym,
            create_idempotency_key: token("create"),
            target_skill_id: skillId,
            mastery_probability: mastery?.probability ?? 0.5,
            confidence: mastery?.confidence ?? 0.25,
            prerequisite_gaps: prerequisiteGaps,
            synthetic: true
          })
        }
      );

      setSelectedSkillId(skillId);
      setSession(created);
      persistLearnerPracticeSession(studentId, created.session_id);

      const loaded = await loadDiagnostic(created.session_target_skill_id);
      await resolveRecommendedItem(created, loaded.id);
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "شروع تمرین تطبیقی با خطا روبه‌رو شد."
      );
    } finally {
      setBusy(false);
    }
  }

  async function submitPracticeEvidence() {
    if (!session || !diagnostic || selectedOption === null) {
      return;
    }

    setBusy(true);
    setError(null);

    try {
      const diagnosticAttempt = await api<AttemptResponse>(
        "/v1/diagnostics/attempt",
        {
          method: "POST",
          body: JSON.stringify({
            student_id: studentId,
            diagnostic_id: diagnostic.id,
            selected_option_index: selectedOption
          })
        }
      );

      const updated = await api<PracticeSession>(
        `/v1/adaptive-practice/sessions/${encodeURIComponent(
          session.session_id
        )}/evidence`,
        {
          method: "POST",
          body: JSON.stringify({
            expected_version: session.version,
            event_id: token("evt"),
            idempotency_key: token("idem"),
            practice_item_id: diagnostic.id,
            correct: diagnosticAttempt.correct,
            mastery_probability: diagnosticAttempt.mastery.probability,
            confidence: diagnosticAttempt.mastery.confidence,
            misconception_ids: diagnosticAttempt.misconceptions.map(
              (item) => item.id
            ),
            synthetic: true
          })
        }
      );

      setAttempt(diagnosticAttempt);
      setSession(updated);
      await resolveRecommendedItem(updated, diagnostic.id);
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "ثبت شواهد تمرین با خطا روبه‌رو شد."
      );
    } finally {
      setBusy(false);
    }
  }

  async function continueCurrentSkill() {
    if (!session) {
      return;
    }

    setBusy(true);
    setError(null);

    try {
      const loaded = await loadDiagnostic(session.session_target_skill_id);
      await resolveRecommendedItem(session, loaded.id);
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "بارگذاری تمرین بعدی با خطا روبه‌رو شد."
      );
    } finally {
      setBusy(false);
    }
  }

  async function followRecommendedSkill() {
    if (!session) {
      return;
    }

    if (
      session.action_target_skill_id !== session.session_target_skill_id
    ) {
      await startPractice(session.action_target_skill_id);
      return;
    }

    setBusy(true);
    setError(null);

    try {
      const loaded = await loadDiagnostic(session.action_target_skill_id);
      await resolveRecommendedItem(session, loaded.id);
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "بارگذاری آیتم پیشنهادی با خطا روبه‌رو شد."
      );
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    const identity = getOrCreateLearnerIdentity();

    setStudentId(identity.studentId);
    setLearnerPseudonym(identity.learnerPseudonym);
    void loadSkills();
  }, []);

  return (
    <main
      dir="rtl"
      className="min-h-screen bg-[radial-gradient(circle_at_top_right,_#dbeafe,_transparent_34%),linear-gradient(180deg,#f8fafc_0%,#eef2ff_100%)] px-4 py-8 text-slate-900 sm:px-6 lg:px-8"
    >
      <div className="mx-auto flex max-w-6xl flex-col gap-6">
        <StudentRuntimeNav current="practice" />
        <header className="rounded-3xl border border-white/80 bg-white/90 p-6 shadow-xl shadow-slate-200/60 backdrop-blur">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="mb-3 inline-flex rounded-full bg-amber-100 px-3 py-1 text-xs font-bold text-amber-800">
                مرحلهٔ تمرین تطبیقی
              </div>
              <h1 className="text-2xl font-black sm:text-3xl">
                تمرین تطبیقی فهمیو
              </h1>
              <p className="mt-2 max-w-3xl text-sm leading-7 text-slate-600">
                تمرین بعدی بر اساس وضعیت یادگیری و پاسخ‌های قبلی انتخاب می‌شود تا روی مهارتی تمرکز کنی که بیشترین ارزش را برای پیشرفتت دارد.
              </p>
            </div>
            <a
              href="/"
              className="rounded-2xl border border-slate-200 bg-white px-4 py-2 text-sm font-bold text-slate-700"
            >
              خانهٔ یادگیری
            </a>
          </div>
        </header>

        <section className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
          <div className="rounded-3xl border border-white/80 bg-white/90 p-6 shadow-lg shadow-slate-200/50">
            <h2 className="text-lg font-black">تمرین بعدی من</h2>
            <p className="mt-2 text-sm leading-7 text-slate-600">
              یک مهارت را انتخاب کن تا فهمیو تمرین مناسب را برای ادامهٔ مسیر آماده کند.
            </p>

            <label className="mt-5 block text-sm font-bold">
              مهارت هدف
              <select
                value={selectedSkillId}
                onChange={(event) => setSelectedSkillId(event.target.value)}
                disabled={busy}
                className="mt-2 w-full rounded-2xl border border-slate-200 bg-white px-4 py-3"
              >
                {skills.map((skill) => (
                  <option key={skill.id} value={skill.id}>
                    {faText(skill.title_fa)} — {faText(skill.id)}
                  </option>
                ))}
              </select>
            </label>

            <button
              type="button"
              onClick={() => void startPractice()}
              data-testid="start-practice"
              disabled={busy || !selectedSkill || !studentId || !learnerPseudonym}
              className="mt-4 rounded-2xl bg-slate-900 px-5 py-3 text-sm font-black text-white disabled:opacity-50"
            >
              {busy ? "در حال پردازش..." : "شروع تمرین"}
            </button>

            {session ? (
              <div className="mt-5 grid gap-3 rounded-2xl bg-slate-50 p-4 text-sm sm:grid-cols-2">
                <div>
                  <span className="text-slate-500">نسخه جلسه:</span>{" "}
                  <strong>{faNumber(session.version)}</strong>
                </div>
                <div>
                  <span className="text-slate-500">ذخیره‌سازی زمان اجرا:</span>{" "}
                  <strong data-testid="persistence-backend">
                    {persistenceLabel(session.persistence_backend)}
                  </strong>
                </div>
                <div>
                  <span className="text-slate-500">تسلط:</span>{" "}
                  <strong>{percent(session.mastery_probability)}</strong>
                </div>
                <div>
                  <span className="text-slate-500">اطمینان:</span>{" "}
                  <strong>{percent(session.confidence)}</strong>
                </div>
                <div>
                  <span className="text-slate-500">بازیابی موفق:</span>{" "}
                  <strong>{faNumber(session.successful_retrievals)}</strong>
                </div>
              </div>
            ) : null}
          </div>

          <aside className="rounded-3xl border border-indigo-100 bg-indigo-950 p-6 text-white shadow-lg">
            <h2 className="text-lg font-black">اقدام بعدی پیشنهادی</h2>
            {session ? (
              <>
                <div className="mt-4 text-2xl font-black">
                  {actionLabels[session.action_type] ?? session.action_type}
                </div>
                <div className="mt-2 text-sm text-indigo-200" dir="ltr">
                  {faText(session.action_target_skill_id)}
                </div>
                <div className="mt-3 rounded-2xl bg-white/10 p-3 text-sm">
                  دلیل: {reasonLabel(session.reason_code)}
                </div>
                {resolution ? (
                  <div
                    data-testid="item-resolution"
                    className="mt-3 rounded-2xl bg-white/10 p-3 text-xs leading-6"
                  >
                    <div dir="ltr">{faText(resolution.practice_item_id)}</div>
                    <div>حالت: {resolutionModeLabel(resolution.resolution_mode)}</div>
                    <div>
                      آیتم‌های نامزد: {faNumber(resolution.candidate_count)} • گونهٔ متفاوت:{" "}
                      {resolution.distinct_variant_available ? "بله" : "خیر"}
                    </div>
                    {resolution.fallback_reason ? (
                      <div className="mt-1 text-amber-200">
                        جایگزین: {fallbackLabel(resolution.fallback_reason)}
                      </div>
                    ) : null}
                  </div>
                ) : null}
                <div className="mt-4 text-xs leading-6 text-indigo-200">
                  این بخش هنوز برای استفادهٔ واقعی دانش‌آموز فعال نشده است • برای تصمیم‌های پرریسک طراحی نشده است
                </div>
              </>
            ) : (
              <p className="mt-3 text-sm leading-7 text-indigo-200">
                پس از شروع جلسه، سیاست نسخهٔ ۳ اقدام بعدی را پیشنهاد می‌کند.
              </p>
            )}
          </aside>
        </section>

        <section className="rounded-3xl border border-white/80 bg-white/90 p-6 shadow-lg shadow-slate-200/50">
          <h2 className="text-lg font-black">۲. ثبت شواهد تمرین</h2>

          {diagnostic ? (
            <>
              <p
                data-testid="diagnostic-prompt"
                className="mt-4 text-base font-bold leading-8"
              >
                {faText(diagnostic.prompt_fa)}
              </p>

              <div className="mt-4 grid gap-3">
                {diagnostic.options_fa.map((option, index) => {
                  const selected = selectedOption === index;
                  return (
                    <button
                      key={`${diagnostic.id}-${index}`}
                      type="button"
                      data-testid={`practice-option-${index}`}
                      disabled={busy || Boolean(attempt)}
                      onClick={() => setSelectedOption(index)}
                      className={`rounded-2xl border px-4 py-3 text-right text-sm transition ${
                        selected
                          ? "border-indigo-500 bg-indigo-50 font-bold"
                          : "border-slate-200 bg-white hover:bg-slate-50"
                      } disabled:opacity-70`}
                    >
                      {faNumber(index + 1)}. {faText(option)}
                    </button>
                  );
                })}
              </div>

              {!attempt ? (
                <button
                  type="button"
                  data-testid="submit-practice"
                  disabled={busy || selectedOption === null}
                  onClick={() => void submitPracticeEvidence()}
                  className="mt-4 rounded-2xl bg-indigo-600 px-5 py-3 text-sm font-black text-white disabled:opacity-50"
                >
                  ثبت پاسخ و به‌روزرسانی مدل یادگیری
                </button>
              ) : (
                <div
                  data-testid="practice-result"
                  className={`mt-5 rounded-2xl p-4 ${
                    attempt.correct
                      ? "bg-emerald-50 text-emerald-900"
                      : "bg-rose-50 text-rose-900"
                  }`}
                >
                  <div className="font-black">
                    {attempt.correct ? "پاسخ درست ثبت شد." : "پاسخ نیاز به اصلاح دارد."}
                  </div>
                  <div className="mt-2 text-sm">
                    تسلط جدید: {percent(attempt.mastery.probability)}
                  </div>

                  <div className="mt-4 flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => void continueCurrentSkill()}
                      disabled={busy}
                      className="rounded-xl bg-white px-4 py-2 text-sm font-bold text-slate-800"
                    >
                      ادامه همین مهارت
                    </button>

                    {session ? (
                      <button
                        type="button"
                        data-testid="follow-recommendation"
                        onClick={() => void followRecommendedSkill()}
                        disabled={busy}
                        className="rounded-xl bg-slate-900 px-4 py-2 text-sm font-bold text-white"
                      >
                        اجرای پیشنهاد حل‌گر
                      </button>
                    ) : null}
                  </div>
                </div>
              )}
            </>
          ) : (
            <p className="mt-3 text-sm text-slate-500">
              برای دریافت تمرین، ابتدا یک جلسه تطبیقی شروع کن.
            </p>
          )}
        </section>

        <section className="rounded-3xl border border-amber-200 bg-amber-50 p-5 text-sm leading-7 text-amber-950">
          <strong>مرز این نسخه:</strong>  اتصال زمان اجرا به مخزن
          پستگرس‌کیوال را فقط با تنظیم صریح محیط و متغیر محرمانه خارج از گیت
          فراهم می‌کند و حل‌گر «اقدام ← آیتم» را به تجربهٔ کاربری متصل می‌کند. چون کاتالوگ
          فعلی برای هر مهارت فقط یک سؤال تشخیصی دارد و فرادادهٔ سختی/راهنمای
          تألیفی ندارد، حل‌گر برای حالت‌های دشوارتر/هم‌سطح/راهنما محدودیت را صریح
          گزارش می‌کند و آیتم جعلی تولید نمی‌کند. استفادهٔ تولیدی و پرریسک
          همچنان غیرفعال‌اند تا دروازهٔ انسانی نسخهٔ ۱٫۷ تکمیل شود.
        </section>

        {error ? (
          <div className="rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm font-bold text-rose-800">
            {error}
          </div>
        ) : null}
      </div>
    </main>
  );
}
