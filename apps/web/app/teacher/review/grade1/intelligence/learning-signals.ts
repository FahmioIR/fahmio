export type LearningSignalType =
  | "mastered"
  | "struggling"
  | "risk"
  | "needs_practice";


export type LearningSignal = {
  studentId: string;

  skillId: string;

  type: LearningSignalType;

  confidence: number;

  evidence: {
    attempts: number;
    correctRate: number;
    lastActivityAt: string;
  };
};


export const learningSignalRules = {
  mastered: {
    minimumCorrectRate: 0.85,
    minimumAttempts: 5,
  },

  struggling: {
    maximumCorrectRate: 0.5,
    minimumAttempts: 3,
  },

  risk: {
    maximumCorrectRate: 0.35,
    minimumAttempts: 5,
  },
} as const;


export function classifyLearningSignal(
  input: LearningSignal["evidence"],
): LearningSignalType {

  if (
    input.attempts >=
      learningSignalRules.risk.minimumAttempts &&
    input.correctRate <=
      learningSignalRules.risk.maximumCorrectRate
  ) {
    return "risk";
  }


  if (
    input.attempts >=
      learningSignalRules.struggling.minimumAttempts &&
    input.correctRate <=
      learningSignalRules.struggling.maximumCorrectRate
  ) {
    return "struggling";
  }


  if (
    input.attempts >=
      learningSignalRules.mastered.minimumAttempts &&
    input.correctRate >=
      learningSignalRules.mastered.minimumCorrectRate
  ) {
    return "mastered";
  }


  return "needs_practice";
}