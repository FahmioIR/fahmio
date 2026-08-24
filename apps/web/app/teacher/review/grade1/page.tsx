"use client";

import { useEffect, useMemo, useState } from "react";

import learningGraph from "../../../../../../data/curriculum/ir/math/g1/learning-graph.json";
import itemBank from "../../../../../../data/curriculum/ir/math/g1/item-bank.json";
import reviewManifest from "../../../../../../data/curriculum/ir/math/g1/review-manifest.json";
import qaEvidence from "../../../../../../data/curriculum/ir/math/g1/qa-evidence-manifest.json";

type Decision = "accept" | "revise" | "reject" | null;
type ReviewKind = "skill" | "diagnostic" | "practice";

type ChecklistKey =
  | "correctness"
  | "age_appropriateness"
  | "clarity"
  | "curriculum_alignment"
  | "misconception_validity"
  | "learning_usefulness"
  | "accessibility";

type ChecklistState = Record<ChecklistKey, boolean | null>;

type ReviewRecord = {
  id: string;
  kind: ReviewKind;
  title: string;
  detail: string;
  skillId?: string;
  misconceptionIds: string[];
};

type DecisionState = {
  decision: Decision;
  rationale: string;
  suggestedRevision: string;
  checklist: ChecklistState;
};

type DecisionMap = Record<string, DecisionState>;

const CHECKLIST: Array<{ key: ChecklistKey; label: string; help: string }> = [
  { key: "correctness", label: "درستی آموزشی", help: "محتوا از نظر ریاضی و هدف آموزشی درست است." },
  { key: "age_appropriateness", label: "تناسب با پایه اول", help: "زبان، پیچیدگی و انتظار عملکرد برای دانش‌آموز پایه اول مناسب است." },
  { key: "clarity", label: "شفافیت", help: "عبارت‌بندی بدون ابهام و قابل فهم است." },
  { key: "curriculum_alignment", label: "هم‌ترازی با برنامه درسی", help: "مهارت یا آیتم با منبع و ساختار رسمی ثبت‌شده هم‌راستاست." },
  { key: "misconception_validity", label: "اعتبار بدفهمی", help: "بدفهمی‌های متصل، از نظر آموزشی مرتبط و قابل استفاده‌اند." },
  { key: "learning_usefulness", label: "کارایی تشخیصی/یادگیری", help: "این رکورد برای سنجش یا تمرین همان مهارت واقعاً مفید است." },
  { key: "accessibility", label: "دسترس‌پذیری", help: "محتوا بدون مانع غیرضروری زبانی یا شناختی قابل استفاده است." },
];

const STORAGE_KEY = "fahmio:g1-math:phase-b-review-draft:v1";

function emptyChecklist(): ChecklistState {
  return {
    correctness: null,
    age_appropriateness: null,
    clarity: null,
    curriculum_alignment: null,
    misconception_validity: null,
    learning_usefulness: null,
    accessibility: null,
  };
}

function emptyDecision(): DecisionState {
  return {
    decision: null,
    rationale: "",
    suggestedRevision: "",
    checklist: emptyChecklist(),
  };
}

const skillRecords: ReviewRecord[] = learningGraph.skills.map((skill) => ({
  id: skill.id,
  kind: "skill",
  title: skill.title_fa,
  detail: skill.objective_fa,
  misconceptionIds: skill.misconception_ids,
}));

const diagnosticRecords: ReviewRecord[] = itemBank.items
  .filter((item) => item.item_type === "diagnostic")
  .map((item) => ({
    id: item.id,
    kind: "diagnostic",
    title: item.prompt_fa,
    detail: "purpose_fa" in item && typeof item.purpose_fa === "string" ? item.purpose_fa : "آیتم تشخیصی",
    skillId: item.skill_id,
    misconceptionIds: item.misconception_ids ?? [],
  }));

const practiceRecords: ReviewRecord[] = itemBank.items
  .filter((item) => item.item_type === "practice")
  .map((item) => ({
    id: item.id,
    kind: "practice",
    title: item.prompt_fa,
    detail: "objective_fa" in item && typeof item.objective_fa === "string" ? item.objective_fa : "آیتم تمرینی",
    skillId: item.skill_id,
    misconceptionIds: "misconception_ids" in item && Array.isArray(item.misconception_ids) ? item.misconception_ids : [],
  }));

const ALL_RECORDS = [...skillRecords, ...diagnosticRecords, ...practiceRecords];

function initialDecisionMap(): DecisionMap {
  return Object.fromEntries(ALL_RECORDS.map((record) => [record.id, emptyDecision()]));
}

function completed(state: DecisionState): boolean {
  if (!state.decision) return false;
  if (CHECKLIST.some((item) => state.checklist[item.key] === null)) return false;
  if ((state.decision === "revise" || state.decision === "reject") && !state.rationale.trim()) return false;
  if (state.decision === "revise" && !state.suggestedRevision.trim()) return false;
  return true;
}

function faNumber(value: number): string {
  return String(value).replace(/\d/g, (digit) => "۰۱۲۳۴۵۶۷۸۹"[Number(digit)]);
}

export default function Grade1TeacherReviewPage() {
  const [decisions, setDecisions] = useState<DecisionMap>(() => initialDecisionMap());
  const [reviewerReference, setReviewerReference] = useState("");
  const [qualificationReference, setQualificationReference] = useState("");
  const [attestation, setAttestation] = useState(false);
  const [activeKind, setActiveKind] = useState<ReviewKind>("skill");
  const [activeId, setActiveId] = useState(skillRecords[0]?.id ?? "");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (!raw) return;
      const parsed = JSON.parse(raw) as {
        decisions?: DecisionMap;
        reviewerReference?: string;
        qualificationReference?: string;
        attestation?: boolean;
      };
      if (parsed.decisions) setDecisions((current) => ({ ...current, ...parsed.decisions }));
      setReviewerReference(parsed.reviewerReference ?? "");
      setQualificationReference(parsed.qualificationReference ?? "");
      setAttestation(parsed.attestation ?? false);
    } catch {
      setNotice("پیش‌نویس محلی قبلی قابل بازیابی نبود؛ یک پیش‌نویس تازه آغاز شد.");
    }
  }, []);

  const visibleRecords = useMemo(
    () => ALL_RECORDS.filter((record) => record.kind === activeKind),
    [activeKind],
  );

  const activeRecord = ALL_RECORDS.find((record) => record.id === activeId) ?? visibleRecords[0];
  const activeState = activeRecord ? decisions[activeRecord.id] ?? emptyDecision() : emptyDecision();

  const counts = useMemo(() => {
    const countFor = (kind: ReviewKind) => {
      const records = ALL_RECORDS.filter((record) => record.kind === kind);
      return {
        total: records.length,
        done: records.filter((record) => completed(decisions[record.id] ?? emptyDecision())).length,
      };
    };
    return {
      skill: countFor("skill"),
      diagnostic: countFor("diagnostic"),
      practice: countFor("practice"),
    };
  }, [decisions]);

  const allComplete = ALL_RECORDS.every((record) => completed(decisions[record.id] ?? emptyDecision()));
  const canExport = allComplete && reviewerReference.trim() && qualificationReference.trim() && attestation;

  function updateActive(patch: Partial<DecisionState>) {
    if (!activeRecord) return;
    setDecisions((current) => ({
      ...current,
      [activeRecord.id]: { ...(current[activeRecord.id] ?? emptyDecision()), ...patch },
    }));
  }

  function setChecklist(key: ChecklistKey, value: boolean) {
    updateActive({ checklist: { ...activeState.checklist, [key]: value } });
  }

  function saveDraft() {
    window.localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({ decisions, reviewerReference, qualificationReference, attestation }),
    );
    setNotice("پیش‌نویس فقط در همین مرورگر ذخیره شد؛ این ذخیره، evidence پذیرش نیست.");
  }

  function exportPayload() {
    if (!canExport) {
      setNotice("ارسال بسته است: همه ۷۵ رکورد، reference صلاحیت و تأیید انسانی باید کامل باشند.");
      return;
    }

    const payload = {
      schema_version: "1.0.0",
      curriculum_id: reviewManifest.curriculum_id,
      review_cycle: reviewManifest.review_cycle,
      inventory: {
        learning_graph_version: reviewManifest.learning_graph.expected_version,
        skill_count: skillRecords.length,
        item_bank_version: reviewManifest.item_bank.expected_version,
        diagnostic_count: diagnosticRecords.length,
        practice_count: practiceRecords.length,
        source_artifact_sha256: reviewManifest.source_artifact_sha256,
      },
      reviewer: {
        reference: reviewerReference.trim(),
        qualification_evidence_reference: qualificationReference.trim(),
      },
      decisions: ALL_RECORDS.map((record) => ({
        id: record.id,
        kind: record.kind,
        decision: decisions[record.id].decision,
        rationale: decisions[record.id].rationale.trim(),
        suggested_revision: decisions[record.id].suggestedRevision.trim() || null,
        checklist: decisions[record.id].checklist,
      })),
      human_attestation: true,
      release_readiness_before_review: qaEvidence.release_readiness,
      synthetic_acceptance_evidence: false,
    };

    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "fahmio-ir-math-g1-qualified-teacher-review.json";
    anchor.click();
    URL.revokeObjectURL(url);
    setNotice("Payload ساختاریافته صادر شد. هنوز باید توسط validator و acceptance bridge اعتبارسنجی شود.");
  }

  function switchKind(kind: ReviewKind) {
    setActiveKind(kind);
    const first = ALL_RECORDS.find((record) => record.kind === kind);
    if (first) setActiveId(first.id);
  }

  const kindLabel: Record<ReviewKind, string> = {
    skill: "مهارت‌ها",
    diagnostic: "تشخیصی",
    practice: "تمرین",
  };

  return (
    <main dir="rtl" className="min-h-screen bg-slate-50 text-slate-900">
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <header className="mb-6 rounded-3xl border border-sky-100 bg-white p-6 shadow-sm">
          <div className="flex flex-col justify-between gap-5 lg:flex-row lg:items-start">
            <div>
              <p className="text-sm font-black text-sky-700">C1.5 · Phase B · بازبینی انسانی واقعی</p>
              <h1 className="mt-2 text-3xl font-black">ریاضی پایه اول · پنل آموزگار بازبین</h1>
              <p className="mt-3 max-w-3xl leading-8 text-slate-600">
                این پنل روی Artifactهای canonical با شناسه <code>IR-MATH-G1</code> کار می‌کند. تصمیم‌ها باید توسط آموزگار واجدصلاحیت ثبت شوند؛ AI یا داده نمایشی حق تولید Evidence پذیرش را ندارد.
              </p>
            </div>
            <div className="rounded-2xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm font-bold text-amber-900">
              وضعیت انتشار: {qaEvidence.release_readiness}
            </div>
          </div>

          <div className="mt-6 grid gap-3 sm:grid-cols-3">
            {(["skill", "diagnostic", "practice"] as const).map((kind) => (
              <button
                key={kind}
                type="button"
                onClick={() => switchKind(kind)}
                className={`rounded-2xl border p-4 text-right transition ${activeKind === kind ? "border-sky-500 bg-sky-50" : "border-slate-200 bg-white hover:border-sky-200"}`}
              >
                <span className="block text-sm font-bold text-slate-500">{kindLabel[kind]}</span>
                <strong className="mt-1 block text-xl">{faNumber(counts[kind].done)} / {faNumber(counts[kind].total)}</strong>
              </button>
            ))}
          </div>
        </header>

        <section className="grid gap-6 lg:grid-cols-[320px_1fr]">
          <aside className="rounded-3xl border border-slate-200 bg-white p-3 shadow-sm">
            <div className="mb-3 px-2 py-2 text-sm font-black">{kindLabel[activeKind]}</div>
            <div className="max-h-[70vh] space-y-2 overflow-y-auto pr-1">
              {visibleRecords.map((record, index) => {
                const done = completed(decisions[record.id] ?? emptyDecision());
                return (
                  <button
                    key={record.id}
                    type="button"
                    onClick={() => setActiveId(record.id)}
                    className={`w-full rounded-2xl border p-3 text-right text-sm transition ${activeId === record.id ? "border-sky-500 bg-sky-50" : "border-slate-200 hover:border-sky-200"}`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-black">{faNumber(index + 1)}.</span>
                      <span className={done ? "text-emerald-700" : "text-slate-400"}>{done ? "کامل" : "باز"}</span>
                    </div>
                    <p className="mt-2 line-clamp-2 font-semibold">{record.title}</p>
                  </button>
                );
              })}
            </div>
          </aside>

          {activeRecord ? (
            <article className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
              <div className="border-b border-slate-100 pb-5">
                <p className="text-xs font-bold text-slate-400">{activeRecord.id}</p>
                <h2 className="mt-2 text-2xl font-black">{activeRecord.title}</h2>
                <p className="mt-3 leading-8 text-slate-600">{activeRecord.detail}</p>
                {activeRecord.skillId ? <p className="mt-2 text-sm text-slate-500">Skill: {activeRecord.skillId}</p> : null}
                {activeRecord.misconceptionIds.length ? <p className="mt-1 text-sm text-slate-500">Misconceptions: {activeRecord.misconceptionIds.join("، ")}</p> : null}
              </div>

              <div className="mt-6">
                <h3 className="mb-3 font-black">تصمیم آموزگار</h3>
                <div className="grid gap-2 sm:grid-cols-3">
                  {(["accept", "revise", "reject"] as const).map((decision) => (
                    <button
                      key={decision}
                      type="button"
                      onClick={() => updateActive({ decision })}
                      className={`rounded-xl border px-4 py-3 font-black ${activeState.decision === decision ? "border-sky-500 bg-sky-600 text-white" : "border-slate-200 bg-white"}`}
                    >
                      {decision === "accept" ? "تأیید" : decision === "revise" ? "نیازمند اصلاح" : "رد"}
                    </button>
                  ))}
                </div>
              </div>

              <div className="mt-7">
                <h3 className="mb-3 font-black">Checklist آموزشی</h3>
                <div className="grid gap-3 sm:grid-cols-2">
                  {CHECKLIST.map((item) => (
                    <div key={item.key} className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <p className="font-bold">{item.label}</p>
                          <p className="mt-1 text-xs leading-6 text-slate-500">{item.help}</p>
                        </div>
                        <div className="flex shrink-0 gap-1">
                          <button type="button" onClick={() => setChecklist(item.key, true)} className={`rounded-lg px-3 py-2 text-xs font-bold ${activeState.checklist[item.key] === true ? "bg-emerald-600 text-white" : "bg-white ring-1 ring-slate-200"}`}>بله</button>
                          <button type="button" onClick={() => setChecklist(item.key, false)} className={`rounded-lg px-3 py-2 text-xs font-bold ${activeState.checklist[item.key] === false ? "bg-rose-600 text-white" : "bg-white ring-1 ring-slate-200"}`}>خیر</button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="mt-7 grid gap-4">
                <label className="grid gap-2 font-bold">
                  توضیح آموزشی / rationale
                  <textarea value={activeState.rationale} onChange={(event) => updateActive({ rationale: event.target.value })} className="min-h-28 rounded-2xl border border-slate-200 p-3 font-normal outline-none focus:border-sky-500" placeholder="برای revise/reject اجباری است؛ در accept نیز در صورت نیاز ثبت شود." />
                </label>
                {activeState.decision === "revise" ? (
                  <label className="grid gap-2 font-bold">
                    اصلاح پیشنهادی
                    <textarea value={activeState.suggestedRevision} onChange={(event) => updateActive({ suggestedRevision: event.target.value })} className="min-h-24 rounded-2xl border border-slate-200 p-3 font-normal outline-none focus:border-sky-500" placeholder="اصلاح پیشنهادی آموزگار را دقیق ثبت کنید." />
                  </label>
                ) : null}
              </div>
            </article>
          ) : null}
        </section>

        <section className="mt-6 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-xl font-black">هویت مرجع و Attestation</h2>
          <p className="mt-2 text-sm leading-7 text-slate-500">PII یا تصویر مدرک را در این فرم وارد نکنید؛ فقط reference غیرحساس سامانه خصوصی/فرآیند احراز ثبت شود.</p>
          <div className="mt-5 grid gap-4 md:grid-cols-2">
            <label className="grid gap-2 font-bold">Reviewer reference<input value={reviewerReference} onChange={(event) => setReviewerReference(event.target.value)} className="rounded-xl border border-slate-200 px-3 py-3 font-normal" placeholder="reviewer-ref-..." /></label>
            <label className="grid gap-2 font-bold">Qualification evidence reference<input value={qualificationReference} onChange={(event) => setQualificationReference(event.target.value)} className="rounded-xl border border-slate-200 px-3 py-3 font-normal" placeholder="qualification-ref-..." /></label>
          </div>
          <label className="mt-5 flex items-start gap-3 rounded-2xl border border-slate-200 bg-slate-50 p-4">
            <input type="checkbox" checked={attestation} onChange={(event) => setAttestation(event.target.checked)} className="mt-1 h-5 w-5" />
            <span className="leading-7">تأیید می‌کنم این تصمیم‌ها را شخصاً به‌عنوان آموزگار واجدصلاحیت بررسی کرده‌ام و هیچ AI، fixture یا داده نمایشی به‌جای قضاوت انسانی من ثبت نشده است.</span>
          </label>

          <div className="mt-6 flex flex-wrap gap-3">
            <button type="button" onClick={saveDraft} className="rounded-xl border border-slate-300 bg-white px-5 py-3 font-black">ذخیره Draft در مرورگر</button>
            <button type="button" onClick={exportPayload} disabled={!canExport} className="rounded-xl bg-sky-700 px-5 py-3 font-black text-white disabled:cursor-not-allowed disabled:opacity-40">خروجی Review Payload</button>
          </div>
          {notice ? <p className="mt-4 rounded-xl bg-slate-100 px-4 py-3 text-sm font-semibold">{notice}</p> : null}
          <p className="mt-4 text-xs leading-6 text-slate-500">Export به‌تنهایی Acceptance نیست؛ payload باید از validator، digest verification و acceptance bridge موجود عبور کند.</p>
        </section>
      </div>
    </main>
  );
}
