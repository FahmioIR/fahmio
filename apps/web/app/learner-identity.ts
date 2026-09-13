export type LearnerIdentity = {
  studentId: string;
  learnerPseudonym: string;
};

const STORAGE_KEY = "fahmio-learner-identity-v1";

function clean(value: unknown): string {
  return typeof value === "string" ? value.trim() : "";
}

function createSubjectId(): string {
  const id = crypto.randomUUID().replaceAll("-", "");

  return id;
}

export function getOrCreateLearnerIdentity(): LearnerIdentity {
  if (typeof window === "undefined") {
    return {
      studentId: "",
      learnerPseudonym: ""
    };
  }

  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);

    if (raw) {
      const parsed = JSON.parse(raw) as Partial<LearnerIdentity>;
      const studentId = clean(parsed.studentId);
      const learnerPseudonym = clean(parsed.learnerPseudonym);

      const validLearnerPseudonym =
        /^lrn_[A-Za-z0-9_-]{8,96}$/.test(learnerPseudonym);

      if (studentId && validLearnerPseudonym) {
        return {
          studentId,
          learnerPseudonym
        };
      }
    }
  } catch {
    // Invalid browser storage must never break the learner runtime.
  }

  const subjectId = createSubjectId();

  const identity: LearnerIdentity = {
    studentId: `fahmio_student_${subjectId}`,
    learnerPseudonym: `lrn_${subjectId}`
  };

  window.localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify(identity)
  );

  return identity;
}

export function persistLearnerStudentId(
  studentId: string
): LearnerIdentity {
  const normalized = studentId.trim();

  if (!normalized) {
    return getOrCreateLearnerIdentity();
  }

  const current = getOrCreateLearnerIdentity();

  const identity: LearnerIdentity = {
    studentId: normalized,
    learnerPseudonym: current.learnerPseudonym
  };

  if (typeof window !== "undefined") {
    window.localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(identity)
    );
  }

  return identity;
}
