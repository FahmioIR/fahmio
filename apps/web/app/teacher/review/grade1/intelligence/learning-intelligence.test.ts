import { describe, expect, it } from "vitest";

import {
  classifyLearningSignal,
} from "./learning-signals";

import {
  generateIntervention,
} from "./intervention-engine";

import {
  createTeacherRecommendation,
} from "./teacher-recommendations";


describe("Grade 1 Learning Intelligence Layer", () => {

  it("detects mastered learning state", () => {
    const signal =
      classifyLearningSignal({
        attempts: 8,
        correctRate: 0.95,
        lastActivityAt: "2026-08-25",
      });

    expect(signal).toBe("mastered");
  });


  it("detects struggling learning state", () => {
    const signal =
      classifyLearningSignal({
        attempts: 5,
        correctRate: 0.45,
        lastActivityAt: "2026-08-25",
      });

    expect(signal).toBe("struggling");
  });


  it("detects learning risk", () => {
    const signal =
      classifyLearningSignal({
        attempts: 8,
        correctRate: 0.25,
        lastActivityAt: "2026-08-25",
      });

    expect(signal).toBe("risk");
  });


  it("creates intervention for risk state", () => {

    const intervention =
      generateIntervention(
        "place-value",
        "risk",
      );


    expect(intervention.action)
      .toBe("review");

    expect(intervention.priority)
      .toBe("high");

  });


  it("creates teacher recommendation", () => {

    const recommendation =
      createTeacherRecommendation({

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


    expect(
      recommendation.intervention.action,
    )
      .toBe("practice");


    expect(
      recommendation.teacherActions,
    )
      .toContain("approve");

  });

});