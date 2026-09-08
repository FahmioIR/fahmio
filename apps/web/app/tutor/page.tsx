"use client";

import { FormEvent, useMemo, useState } from "react";
import { StudentRuntimeNav } from "../student-runtime-nav";

type TutorResponse = {
  policy_version: string;
  mode: string;
  tutor_message_fa: string;
  next_prompt_type: string;
  answer_revealed: false;
  synthetic: true;
  production_eligible: false;
  high_stakes_eligible: false;
  llm_provider: "none";
};

const apiUrl =
  process.env.NEXT_PUBLIC_LEARNING_ENGINE_URL ?? "http://127.0.0.1:8000";

const PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹";

function toPersianDigits(value: string | number): string {
  return String(value)
    .replace(/[0-9]/g, (digit) => PERSIAN_DIGITS[Number(digit)])
    .replace(".", "٫");
}

function toAsciiDigits(value: string): string {
  return value.replace(
    /[۰-۹]/g,
    (digit) => String(PERSIAN_DIGITS.indexOf(digit))
  );
}

function parsePersianNumber(value: string): number | null {
  const ascii = value
    .replace(/[۰-۹]/g, (digit) => String(PERSIAN_DIGITS.indexOf(digit)))
    .replace("٫", ".");

  const parsed = Number(ascii);
  return Number.isFinite(parsed) ? parsed : null;
}

export default function TutorPage() {
  const [skillId, setSkillId] = useState("IR-MATH-G8-NUM-004");
  const [learnerMessage, setLearnerMessage] = useState(
    "نمی‌دانم برای حل این مسئله از کجا شروع کنم.",
  );
  const [evidence, setEvidence] = useState<"unknown" | "correct" | "incorrect">(
    "unknown",
  );
  const [hintLevel, setHintLevel] = useState(0);
  const [mastery, setMastery] = useState(0.5);
  const [response, setResponse] = useState<TutorResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const sessionId = useMemo(
    () => `ses_m40_web_${Math.random().toString(36).slice(2, 12)}`,
    [],
  );

  async function submit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResponse(null);

    try {
      const result = await fetch(`${apiUrl}/v1/socratic-tutor/respond`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          target_skill_id: skillId,
          learner_message: learnerMessage,
          evidence_correct:
            evidence === "unknown" ? null : evidence === "correct",
          misconception_ids: evidence === "incorrect" ? ["demo-misconception"] : [],
          hint_level: hintLevel,
          mastery_probability: mastery,
          confidence: 0.6,
          synthetic: true,
        }),
      });

      if (!result.ok) {
        throw new Error(`خطای ارتباط با سرویس: ${toPersianDigits(result.status)}`);
      }

      setResponse((await result.json()) as TutorResponse);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "خطای ناشناخته");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main dir="rtl" className="mx-auto min-h-screen max-w-4xl px-5 py-10 text-slate-900">
      <StudentRuntimeNav current="tutor" />
      <div className="mb-3 inline-flex rounded-full bg-indigo-100 px-3 py-1 text-xs font-bold text-indigo-800">
        راهنمای آموزشی
      </div>
      <h1 className="text-3xl font-black tracking-tight">با سؤال درست، خودت به جواب برس</h1>
      <p className="mt-3 max-w-2xl leading-8 text-slate-600">
        اگر در حل مسئله گیر کردی، فهمیو با سؤال و سرنخ مرحله‌ای کمک می‌کند مسیر فکری خودت را پیدا کنی؛ بدون اینکه جواب را مستقیم بگوید.
      </p>

      <section className="mt-6 rounded-3xl border border-amber-200 bg-amber-50 p-5 text-sm leading-7 text-amber-950">
        راهنما برای کمک آموزشی طراحی شده و پاسخ نهایی را مستقیم آشکار نمی‌کند.
      </section>

      <form onSubmit={submit} className="mt-8 space-y-5 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <label className="block">
          <span className="mb-2 block text-sm font-bold">شناسه مهارت</span>
          <input
            data-testid="skill-id"
            value={toPersianDigits(skillId)}
            onChange={(event) => setSkillId(toAsciiDigits(event.target.value))}
            className="w-full rounded-xl border border-slate-300 px-4 py-3"
          />
        </label>

        <label className="block">
          <span className="mb-2 block text-sm font-bold">حرف یا سؤال یادگیرنده</span>
          <textarea
            data-testid="learner-message"
            value={learnerMessage}
            onChange={(event) => setLearnerMessage(event.target.value)}
            className="min-h-28 w-full rounded-xl border border-slate-300 px-4 py-3"
          />
        </label>

        <div className="grid gap-4 md:grid-cols-3">
          <label className="block">
            <span className="mb-2 block text-sm font-bold">شواهد پاسخ</span>
            <select
              data-testid="evidence"
              value={evidence}
              onChange={(event) =>
                setEvidence(event.target.value as "unknown" | "correct" | "incorrect")
              }
              className="w-full rounded-xl border border-slate-300 px-4 py-3"
            >
              <option value="unknown">نامشخص</option>
              <option value="correct">درست</option>
              <option value="incorrect">نادرست</option>
            </select>
          </label>

          <label className="block">
            <span className="mb-2 block text-sm font-bold">سطح راهنمایی</span>
            <select
              data-testid="hint-level"
              value={hintLevel}
              onChange={(event) => setHintLevel(Number(event.target.value))}
              className="w-full rounded-xl border border-slate-300 px-4 py-3"
            >
              <option value={0}>بدون راهنمایی</option>
              <option value={1}>راهنمایی ۱</option>
              <option value={2}>راهنمایی ۲</option>
              <option value={3}>راهنمایی ۳</option>
            </select>
          </label>

          <label className="block">
            <span className="mb-2 block text-sm font-bold">برآورد تسلط</span>
            <input
              data-testid="mastery"
              type="text"
              inputMode="decimal"
              value={toPersianDigits(mastery)}
              onChange={(event) => {
                const next = parsePersianNumber(event.target.value);

                if (next !== null && next >= 0 && next <= 1) {
                  setMastery(next);
                }
              }}
              className="w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </label>
        </div>

        <button
          data-testid="ask-tutor"
          disabled={loading}
          className="rounded-xl bg-slate-950 px-5 py-3 font-bold text-white disabled:opacity-50"
        >
          {loading ? "در حال بررسی…" : "یک سرنخ به من بده"}
        </button>
      </form>

      {error ? (
        <div data-testid="tutor-error" className="mt-6 rounded-2xl bg-red-50 p-4 text-red-800">
          {error}
        </div>
      ) : null}

      {response ? (
        <section data-testid="tutor-response" className="mt-6 rounded-3xl border border-indigo-200 bg-indigo-50 p-6">
          <div className="text-xs font-bold uppercase tracking-wide text-indigo-700">
            {response.policy_version} • {response.mode}
          </div>
          <p className="mt-3 text-lg font-bold leading-9 text-indigo-950">
            {response.tutor_message_fa}
          </p>
          <div className="mt-4 text-xs leading-6 text-indigo-800">
            پاسخ نهایی مستقیم نمایش داده نمی‌شود؛ هدف، کمک به فکر کردن و رسیدن به پاسخ است.
          </div>
        </section>
      ) : null}
    </main>
  );
}
