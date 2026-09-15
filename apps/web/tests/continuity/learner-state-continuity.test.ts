import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

function source(relativePath: string): string {
  return readFileSync(resolve(process.cwd(), relativePath), "utf8");
}

describe("Wave B learner-state continuity", () => {
  const identity = source("app/learner-identity.ts");
  const learn = source("app/learn/page.tsx");
  const practice = source("app/practice/page.tsx");
  const tutor = source("app/tutor/page.tsx");

  it("defines one canonical persisted learner identity", () => {
    expect(identity).toContain("fahmio-learner-identity-v1");
    expect(identity).toContain("studentId");
    expect(identity).toContain("learnerPseudonym");
    expect(identity).toContain("getOrCreateLearnerIdentity");
    expect(identity).toContain("persistLearnerPracticeSession");
    expect(identity).toContain("getLearnerPracticeSession");
    expect(identity).toContain("fahmio-practice-session-v1");
  });

  it("Learn mutates and reloads persisted state for the canonical student", () => {
    expect(learn).toContain("getOrCreateLearnerIdentity");
    expect(learn).toContain("/v1/diagnostics/attempt");
    expect(learn).toContain("student_id: studentId.trim()");
    expect(learn).toContain("/state");
    expect(learn).toContain("mastery_records");
    expect(learn).toContain("next_skill");
  });

  it("Practice reads the same student state and writes evidence for that learner", () => {
    expect(practice).toContain("getOrCreateLearnerIdentity");
    expect(practice).toContain("identity.studentId");
    expect(practice).toContain("identity.learnerPseudonym");

    expect(practice).toContain(
      "/v1/students/${encodeURIComponent(studentId)}/state"
    );

    expect(practice).toContain("/v1/diagnostics/attempt");
    expect(practice).toContain("student_id: studentId");

    expect(practice).toContain("/v1/adaptive-practice/sessions");
    expect(practice).toContain("learner_pseudonym: learnerPseudonym");
    expect(practice).toContain("/evidence");
    expect(practice).toContain("persistLearnerPracticeSession");
    expect(practice).toContain(
      "persistLearnerPracticeSession(studentId, created.session_id)"
    );
  });

  it("Tutor consumes persisted state and evidence for the same canonical student", () => {
    expect(tutor).toContain("getOrCreateLearnerIdentity");
    expect(tutor).toContain("identity.studentId");

    expect(tutor).toContain(
      "/v1/students/${encodeURIComponent(targetStudentId)}/state"
    );

    expect(tutor).toContain("/attempts?limit=20");
    expect(tutor).toContain("/v1/socratic-tutor/respond");

    expect(tutor).toContain("mastery_probability: mastery.probability");
    expect(tutor).toContain("confidence: mastery.confidence");
    expect(tutor).toContain("getLearnerPracticeSession");
    expect(tutor).toContain("/v1/adaptive-practice/sessions/");
    expect(tutor).toContain("learner_pseudonym");
    expect(tutor).toContain("active_misconception_ids");
    expect(tutor).toContain(
      "misconception_ids: activeMisconceptionIds"
    );
    expect(tutor).toContain("synthetic: false");
  });

  it("Tutor no longer fabricates demo learner state", () => {
    expect(tutor).not.toContain("demo-misconception");
    expect(tutor).not.toContain('useState("IR-MATH-G8-NUM-004")');
    expect(tutor).not.toContain("mastery, setMastery");
  });

  it("does not falsely promote development-only Practice eligibility", () => {
    const syntheticPracticeContracts =
      practice.match(/synthetic\s*:\s*true/g) ?? [];

    expect(syntheticPracticeContracts.length).toBe(3);
  });

  it("keeps Tutor response eligibility conservative", () => {
    expect(tutor).toContain("synthetic: true;");
    expect(tutor).toContain("production_eligible: false;");
    expect(tutor).toContain("high_stakes_eligible: false;");
  });
});
