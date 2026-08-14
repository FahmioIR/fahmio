export type MasteryLabel =
  | "NOT_STARTED"
  | "LEARNING"
  | "AT_RISK"
  | "MASTERED";

export interface SkillRef {
  id: string;
  titleFa: string;
  prerequisiteIds: string[];
}

export interface MasteryEstimate {
  studentId: string;
  skillId: string;
  probability: number;
  confidence: number;
  label: MasteryLabel;
  algorithmVersion: string;
}
