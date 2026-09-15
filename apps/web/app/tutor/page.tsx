"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";
import {
  getLearnerPracticeSession,
  getOrCreateLearnerIdentity
} from "../learner-identity";
import { StudentRuntimeNav } from "../student-runtime-nav";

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

type AttemptRecord = {
  id: number;
  student_id: string;
  skill_id: string;
  diagnostic_id: string | null;
  selected_option_index: number | null;
  correct: boolean;
  prior_probability: number;
  probability: number;
  confidence: number;
  label: string;
  algorithm_version: string;
  created_at: string;
};

type AttemptHistory = {
  student_id: string;
  count: number;
  attempts: AttemptRecord[];
};

type PracticeSession = {
  session_id: string;
  learner_pseudonym: string;
  session_target_skill_id: string;
  active_misconception_ids: string[];
};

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

function toPersianDigits(value: string | number): string {
  return String(value)
    .replace(/[0-9]/g, (digit) => PERSIAN_DIGITS[Number(digit)])
    .replace(".", "٫");
}

function percent(value: number): string {
  return `${toPersianDigits(Math.round(value * 100))}٪`;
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
        : `خطای ارتباط با سرویس: ${toPersianDigits(response.status)}`;

    throw new Error(detail);
  }

  return payload as T;
}

export default function TutorPage() {
  const [studentId, setStudentId] = useState("");
  const [studentState, setStudentState] = useState<StudentState | null>(null);
  const [attemptHistory, setAttemptHistory] =
    useState<AttemptHistory | null>(null);
  const [practiceSession, setPracticeSession] =
    useState<PracticeSession | null>(null);
  const [learnerMessage, setLearnerMessage] = useState(
    "در این بخش نیاز به راهنمایی دارم."
  );
  const [response, setResponse] = useState<TutorResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const latestAttempt = useMemo(
    () => attemptHistory?.attempts[0] ?? null,
    [attemptHistory]
  );

  const targetSkillId = useMemo(() => {
    if (studentState?.next_skill?.id) {
      return studentState.next_skill.id;
    }

    if (latestAttempt?.skill_id) {
      return latestAttempt.skill_id;
    }

    return studentState?.mastery_records.at(-1)?.skill_id ?? "";
  }, [studentState, latestAttempt]);

  const mastery = useMemo(() => {
    if (!targetSkillId || !studentState) {
      return null;
    }

    return (
      studentState.mastery_records.find(
        (record) => record.skill_id === targetSkillId
      ) ??
      studentState.mastery_records.at(-1) ??
      null
    );
  }, [studentState, targetSkillId]);

  const activeMisconceptionIds = useMemo(() => {
    if (
      !practiceSession ||
      practiceSession.session_target_skill_id !== targetSkillId
    ) {
      return [];
    }

    return practiceSession.active_misconception_ids;
  }, [practiceSession, targetSkillId]);

  const sessionId = useMemo(() => {
    if (!studentId) {
      return "";
    }

    return `ses_tutor_${studentId
      .replace(/[^A-Za-z0-9_-]/g, "_")
      .slice(-72)}`;
  }, [studentId]);

  async function loadLearnerContext(
    targetStudentId: string,
    targetLearnerPseudonym: string
  ) {
    setLoading(true);
    setError("");

    try {
      const practiceSessionId =
        getLearnerPracticeSession(targetStudentId);

      const [state, attempts, persistedPractice] = await Promise.all([
        api<StudentState>(
          `/v1/students/${encodeURIComponent(targetStudentId)}/state`
        ),
        api<AttemptHistory>(
          `/v1/students/${encodeURIComponent(
            targetStudentId
          )}/attempts?limit=20`
        ),
        practiceSessionId
          ? api<PracticeSession>(
              `/v1/adaptive-practice/sessions/${encodeURIComponent(
                practiceSessionId
              )}`
            ).catch(() => null)
          : Promise.resolve(null)
      ]);

      setStudentState(state);
      setAttemptHistory(attempts);
      setPracticeSession(
        persistedPractice?.learner_pseudonym === targetLearnerPseudonym
          ? persistedPractice
          : null
      );
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "بارگذاری وضعیت یادگیری با خطا روبه‌رو شد."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    const identity = getOrCreateLearnerIdentity();

    setStudentId(identity.studentId);
    void loadLearnerContext(
      identity.studentId,
      identity.learnerPseudonym
    );
  }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();

    if (!targetSkillId || !mastery || !sessionId) {
      setError(
        "هنوز شواهد یادگیری کافی برای راهنمای تطبیقی ثبت نشده است. ابتدا یک فعالیت یادگیری یا تمرین انجام بده."
      );
      return;
    }

    setLoading(true);
    setError("");
    setResponse(null);

    try {
      const result = await api<TutorResponse>(
        "/v1/socratic-tutor/respond",
        {
          method: "POST",
          body: JSON.stringify({
            session_id: sessionId,
            target_skill_id: targetSkillId,
            practice_item_id: latestAttempt?.diagnostic_id ?? null,
            learner_message: learnerMessage,
            evidence_correct:
              latestAttempt?.skill_id === targetSkillId
                ? latestAttempt.correct
                : null,
            misconception_ids: activeMisconceptionIds,
            hint_level:
              latestAttempt?.skill_id === targetSkillId &&
              !latestAttempt.correct
                ? 1
                : 0,
            mastery_probability: mastery.probability,
            confidence: mastery.confidence,
            synthetic: false
          })
        }
      );

      setResponse(result);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "خطای ناشناخته");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main
      dir="rtl"
      className="mx-auto min-h-screen max-w-4xl px-5 py-10 text-slate-900"
    >
      <StudentRuntimeNav current="tutor" />

      <div className="mb-3 mt-6 inline-flex rounded-full bg-indigo-100 px-3 py-1 text-xs font-bold text-indigo-800">
        راهنمای آموزشی تطبیقی
      </div>

      <h1 className="text-3xl font-black tracking-tight">
        راهنمایی بر اساس مسیر واقعی یادگیری تو
      </h1>

      <p className="mt-3 max-w-2xl leading-8 text-slate-600">
        فهمیو وضعیت یادگیری و آخرین شواهد ثبت‌شده را می‌خواند و راهنمایی را بر
        همان اساس ادامه می‌دهد.
      </p>

      {studentState ? (
        <section className="mt-6 grid gap-3 sm:grid-cols-3">
          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="text-xs font-bold text-slate-500">
              تعداد فعالیت‌ها
            </div>
            <div className="mt-2 text-2xl font-black">
              {toPersianDigits(studentState.attempt_count)}
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="text-xs font-bold text-slate-500">
              مهارت فعال
            </div>
            <div className="mt-2 break-words text-sm font-black">
              {studentState.next_skill?.title_fa ||
                targetSkillId ||
                "هنوز مشخص نشده"}
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="text-xs font-bold text-slate-500">
              تسلط فعلی
            </div>
            <div className="mt-2 text-2xl font-black">
              {mastery ? percent(mastery.probability) : "—"}
            </div>
          </div>
        </section>
      ) : null}

      {error ? (
        <div className="mt-6 rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm font-semibold text-rose-900">
          {error}
        </div>
      ) : null}

      <form
        onSubmit={submit}
        className="mt-8 space-y-5 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <label className="block">
          <span className="mb-2 block text-sm font-bold">
            سؤال یا بخشی که در آن نیاز به راهنمایی داری
          </span>

          <textarea
            data-testid="learner-message"
            value={learnerMessage}
            onChange={(event) => setLearnerMessage(event.target.value)}
            className="min-h-32 w-full rounded-xl border border-slate-300 px-4 py-3"
          />
        </label>

        <button
          type="submit"
          disabled={loading || !mastery || !targetSkillId}
          className="w-full rounded-xl bg-indigo-600 px-5 py-3.5 font-black text-white disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? "در حال بررسی..." : "راهنمایی بر اساس وضعیت من"}
        </button>
      </form>

      {response ? (
        <section className="mt-6 rounded-3xl border border-indigo-200 bg-indigo-50 p-6">
          <div className="text-sm font-black text-indigo-950">
            راهنمای فهمیو
          </div>
          <p className="mt-3 leading-8 text-indigo-950">
            {response.tutor_message_fa}
          </p>
        </section>
      ) : null}
    </main>
  );
}
