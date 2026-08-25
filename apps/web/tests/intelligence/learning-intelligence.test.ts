import { describe, expect, it } from "vitest";

import {
  classifyLearningSignal,
} from "../../app/teacher/review/grade1/intelligence/learning-signals";

import {
  generateIntervention,
} from "../../app/teacher/review/grade1/intelligence/intervention-engine";

import {
  createTeacherRecommendation,
} from "../../app/teacher/review/grade1/intelligence/teacher-recommendations";


describe("Grade 1 Learning Intelligence Layer", () => {

  it("detects mastered learning state", () => {

    expect(
      classifyLearningSignal({
        attempts: 8,
        correctRate: 0.95,
        lastActivityAt: "2026-08-25",
      }),
    ).toBe("mastered");

  });


  it("detects struggling learning state", () => {

    expect(
      classifyLearningSignal({
        attempts: 5,
        correctRate: 0.45,
        lastActivityAt: "2026-08-25",
      }),
    ).toBe("struggling");

  });


  it("detects risk state", () => {

    expect(
      classifyLearningSignal({
        attempts: 8,
        correctRate: 0.25,
        lastActivityAt: "2026-08-25",
      }),
    ).toBe("risk");

  });


  it("creates intervention", () => {

    const result = generateIntervention(
      "place-value",
      "risk",
    );

    expect(result.action)
      .toBe("review");

  });


  it("creates teacher recommendation", () => {

    const result = createTeacherRecommendation({

      studentId: "student-001",
      skillId: "addition",
      type: "struggling",
      confidence: 0.8,

      evidence: {
        attempts: 5,
        correctRate: 0.45,
        lastActivityAt: "2026-08-25",
      },

    });


    expect(result.teacherActions)
      .toContain("approve");

  });

});