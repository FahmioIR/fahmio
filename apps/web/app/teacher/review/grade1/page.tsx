"use client";

import { useMemo, useState } from "react";

import TeacherIntelligencePanel from "./components/intelligence/panel/TeacherIntelligencePanel";
import { grade1ReviewSnapshot } from "./data/grade1-review-snapshot";

type ReviewKind = "skills" | "diagnostic" | "practice";
type Decision = "accept" | "revise" | "reject" | null;

type ReviewItem = {
  id: string;
  title: string;
  description: string;
};

type ReviewState = {
  decision: Decision;
  rationale: string;
};

const REVIEW_ITEMS: Record<ReviewKind, ReviewItem[]> = {
  skills: Array.from(
    {
      length:
        grade1ReviewSnapshot.inventory.learningGraph.skillCount,
    },
    (_, index) => ({
      id: `skill-${index + 1}`,
      title: `مهارت ${index + 1}`,
      description: "مهارت آموزشی ریاضی پایه اول",
    }),
  ),

  diagnostic: Array.from(
    {
      length:
        grade1ReviewSnapshot.inventory.itemBank.diagnosticCount,
    },
    (_, index) => ({
      id: `diagnostic-${index + 1}`,
      title: `آیتم تشخیصی ${index + 1}`,
      description: "آیتم ارزیابی تشخیصی",
    }),
  ),

  practice: Array.from(
    {
      length:
        grade1ReviewSnapshot.inventory.itemBank.practiceCount,
    },
    (_, index) => ({
      id: `practice-${index + 1}`,
      title: `آیتم تمرینی ${index + 1}`,
      description: "آیتم تمرین و تثبیت یادگیری",
    }),
  ),
};

function createInitialState() {
  const result: Record<string, ReviewState> = {};

  Object.values(REVIEW_ITEMS)
    .flat()
    .forEach((item) => {
      result[item.id] = {
        decision: null,
        rationale: "",
      };
    });

  return result;
}

export default function Grade1TeacherReviewPage() {
  const [activeKind, setActiveKind] =
    useState<ReviewKind>("skills");

  const [reviews, setReviews] =
    useState<Record<string, ReviewState>>(createInitialState);

  const [reviewerReference, setReviewerReference] =
    useState("");

  const [
    qualificationReference,
    setQualificationReference,
  ] = useState("");

  const [attestation, setAttestation] =
    useState(false);

  const items = REVIEW_ITEMS[activeKind];

  const progress = useMemo(() => {
    const all = Object.values(reviews);

    return {
      total: all.length,
      completed: all.filter(
        (item) => item.decision !== null,
      ).length,
    };
  }, [reviews]);

  const canExport =
    progress.completed === progress.total &&
    reviewerReference.trim() &&
    qualificationReference.trim() &&
    attestation;

  function updateReview(
    id: string,
    patch: Partial<ReviewState>,
  ) {
    setReviews((current) => ({
      ...current,

      [id]: {
        ...current[id],
        ...patch,
      },
    }));
  }

  function saveDraft() {
    localStorage.setItem(
      "fahmio-grade1-review-draft",

      JSON.stringify({
        reviews,
        reviewerReference,
        qualificationReference,
        attestation,
      }),
    );

    alert(
      "پیش‌نویس ذخیره شد. این داده Evidence پذیرش نیست.",
    );
  }

  function exportReview() {
    if (!canExport) {
      alert(
        "ارسال بسته است. تمام Reviewها، مرجع بازبین، مرجع صلاحیت و تأیید انسانی باید تکمیل شوند.",
      );

      return;
    }

    const payload = {
      schemaVersion:
        grade1ReviewSnapshot.schemaVersion,

      curriculum:
        grade1ReviewSnapshot.curriculum.id,

      inventory:
        grade1ReviewSnapshot.inventory,

      reviewer: {
        reference:
          reviewerReference.trim(),

        qualificationReference:
          qualificationReference.trim(),
      },

      reviews,

      humanAttestation: true,

      governance:
        grade1ReviewSnapshot.governance,
    };

    const blob = new Blob(
      [JSON.stringify(payload, null, 2)],
      {
        type: "application/json",
      },
    );

    const url =
      URL.createObjectURL(blob);

    const anchor =
      document.createElement("a");

    anchor.href = url;

    anchor.download =
      "IR-MATH-G1-phase-b-review.json";

    anchor.click();

    URL.revokeObjectURL(url);
  }

  return (
    <main
      dir="rtl"
      className="min-h-screen bg-slate-50 p-6 text-slate-900"
    >
      <div className="mx-auto max-w-7xl space-y-6">

        <header className="rounded-3xl bg-white p-6 shadow">

          <p className="text-sm font-bold text-blue-700">
            C1.5 Phase B
          </p>

          <h1 className="mt-2 text-3xl font-black">
            پنل بازبینی آموزگار ریاضی پایه اول
          </h1>

          <p className="mt-3">
            {
              grade1ReviewSnapshot
                .curriculum
                .titleFa
            }

            {" — "}

            {
              grade1ReviewSnapshot
                .inventory
                .totalReviewRecords
            }

            {" رکورد برای بازبینی انسانی"}
          </p>

          <div className="mt-4 rounded-xl bg-amber-50 p-4">
            وضعیت انتشار:

            {" "}

            {
              grade1ReviewSnapshot
                .governance
                .releaseState
            }
          </div>

        </header>

        <TeacherIntelligencePanel />

        <section className="grid gap-6 lg:grid-cols-4">

          <aside className="rounded-3xl bg-white p-4 shadow">

            {(
              [
                ["skills", "مهارت‌ها"],
                ["diagnostic", "تشخیصی"],
                ["practice", "تمرین"],
              ] as const
            ).map(([key, label]) => (

              <button
                key={key}

                type="button"

                onClick={() =>
                  setActiveKind(key)
                }

                className={`mb-2 w-full rounded-xl border p-3 text-right ${
                  activeKind === key
                    ? "border-blue-500 bg-blue-50 font-bold text-blue-800"
                    : "border-slate-200 bg-white"
                }`}
              >
                {label}
              </button>

            ))}

          </aside>

          <section className="rounded-3xl bg-white p-6 shadow lg:col-span-3">

            <h2 className="text-xl font-black">
              پیشرفت:

              {" "}

              {progress.completed}

              /

              {progress.total}
            </h2>

            <p className="mt-2 text-sm leading-7 text-slate-500">
              تصمیم‌های این بخش Evidence انسانی هستند و
              توسط Intelligence Panel به‌صورت خودکار
              تکمیل نمی‌شوند.
            </p>

            <div className="mt-5 grid gap-3">

              {items.map((item) => {

                const state =
                  reviews[item.id];

                return (
                  <article
                    key={item.id}

                    className="rounded-2xl border border-slate-200 p-4"
                  >

                    <h3 className="font-bold">
                      {item.title}
                    </h3>

                    <p className="mt-2 text-sm text-slate-600">
                      {item.description}
                    </p>

                    <div className="mt-4 flex flex-wrap gap-2">

                      {(
                        [
                          [
                            "accept",
                            "تایید",
                          ],
                          [
                            "revise",
                            "نیاز به اصلاح",
                          ],
                          [
                            "reject",
                            "رد",
                          ],
                        ] as const
                      ).map(
                        ([
                          value,
                          label,
                        ]) => (

                          <button
                            key={value}

                            type="button"

                            onClick={() =>
                              updateReview(
                                item.id,
                                {
                                  decision:
                                    value,
                                },
                              )
                            }

                            className={`rounded-lg border px-3 py-2 ${
                              state.decision === value
                                ? "border-blue-500 bg-blue-50 font-bold text-blue-800"
                                : "border-slate-200"
                            }`}
                          >
                            {label}
                          </button>

                        ),
                      )}

                    </div>

                    {state.decision && (

                      <textarea
                        className="mt-4 min-h-24 w-full rounded-xl border border-slate-200 p-3"

                        placeholder="دلیل آموزشی"

                        value={
                          state.rationale
                        }

                        onChange={(
                          event,
                        ) =>
                          updateReview(
                            item.id,
                            {
                              rationale:
                                event
                                  .target
                                  .value,
                            },
                          )
                        }
                      />

                    )}

                  </article>
                );
              })}

            </div>

          </section>

        </section>

        <section className="rounded-3xl bg-white p-6 shadow">

          <h2 className="font-black">
            اطلاعات بازبین انسانی
          </h2>

          <p className="mt-2 text-sm leading-7 text-slate-500">
            اطلاعات هویتی خام یا مدرک صلاحیت در Git
            ذخیره نمی‌شود؛ فقط reference قابل ممیزی
            ثبت می‌شود.
          </p>

          <input
            className="mt-3 w-full rounded-xl border border-slate-200 p-3"

            placeholder="Reviewer Reference"

            value={
              reviewerReference
            }

            onChange={(event) =>
              setReviewerReference(
                event.target.value,
              )
            }
          />

          <input
            className="mt-3 w-full rounded-xl border border-slate-200 p-3"

            placeholder="Qualification Reference"

            value={
              qualificationReference
            }

            onChange={(event) =>
              setQualificationReference(
                event.target.value,
              )
            }
          />

          <label className="mt-4 flex items-start gap-2">

            <input
              type="checkbox"

              checked={
                attestation
              }

              onChange={(event) =>
                setAttestation(
                  event.target.checked,
                )
              }
            />

            <span>
              تایید می‌کنم این بازبینی توسط انسان
              واجدصلاحیت انجام شده است.
            </span>

          </label>

          <div className="mt-5 flex flex-wrap gap-3">

            <button
              type="button"

              onClick={
                saveDraft
              }

              className="rounded-xl border border-slate-200 px-5 py-3"
            >
              ذخیره Draft
            </button>

            <button
              type="button"

              onClick={
                exportReview
              }

              disabled={
                !canExport
              }

              className="rounded-xl bg-blue-600 px-5 py-3 text-white disabled:cursor-not-allowed disabled:opacity-40"
            >
              Export Review Package
            </button>

          </div>

        </section>

      </div>
    </main>
  );
}
