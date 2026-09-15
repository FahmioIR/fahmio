export type LearnerIdentity = {
  studentId: string;
  learnerPseudonym: string;
};

const STORAGE_KEY = "fahmio-learner-identity-v1";
const PRACTICE_SESSION_KEY_PREFIX = "fahmio-practice-session-v1";

function practiceSessionStorageKey(studentId: string): string {
  return `${PRACTICE_SESSION_KEY_PREFIX}:${studentId.trim()}`;
}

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

export function persistLearnerPracticeSession(
  studentId: string,
  sessionId: string
): void {
  if (typeof window === "undefined") {
    return;
  }

  const normalizedStudentId = studentId.trim();
  const normalizedSessionId = sessionId.trim();

  if (
    !normalizedStudentId ||
    !/^ses_[A-Za-z0-9_-]{8,96}$/.test(normalizedSessionId)
  ) {
    return;
  }

  window.localStorage.setItem(
    practiceSessionStorageKey(normalizedStudentId),
    normalizedSessionId
  );
}

export function getLearnerPracticeSession(studentId: string): string {
  if (typeof window === "undefined") {
    return "";
  }

  const normalizedStudentId = studentId.trim();

  if (!normalizedStudentId) {
    return "";
  }

  try {
    const sessionId =
      window.localStorage
        .getItem(practiceSessionStorageKey(normalizedStudentId))
        ?.trim() ?? "";

    return /^ses_[A-Za-z0-9_-]{8,96}$/.test(sessionId)
      ? sessionId
      : "";
  } catch {
    return "";
  }
}
