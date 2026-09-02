const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const { spawnSync } = require("node:child_process");

const root = process.cwd();
const evidencePath = path.join(
  root,
  "data/curriculum/ir/science/g1/release-readiness-evidence.json",
);

const REQUIRED_LABEL = "AUTOMATED QA ONLY / NOT HUMAN ACCEPTANCE EVIDENCE";

function readJson(relativePath) {
  const fullPath = path.join(root, relativePath);
  if (!fs.existsSync(fullPath)) {
    throw new Error(`Missing required artifact: ${relativePath}`);
  }
  return JSON.parse(fs.readFileSync(fullPath, "utf8"));
}

function sha256(relativePath) {
  const fullPath = path.join(root, relativePath);
  return crypto.createHash("sha256").update(fs.readFileSync(fullPath)).digest("hex");
}

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

function runValidator(relativePath) {
  const result = spawnSync(process.execPath, [relativePath], {
    cwd: root,
    encoding: "utf8",
  });

  return {
    path: relativePath,
    status: result.status === 0 ? "pass" : "fail",
    exit_code: result.status,
    stdout: (result.stdout || "").trim(),
    stderr: (result.stderr || "").trim(),
  };
}

const artifacts = {
  official_source: "data/curriculum/ir/science/g1/official-source.json",
  official_structure: "data/curriculum/ir/science/g1/official-structure.json",
  graph_contract: "data/curriculum/ir/science/g1/graph-contract.json",
  learning_graph: "data/curriculum/ir/science/g1/learning-graph.json",
  learning_graph_coverage: "data/curriculum/ir/science/g1/learning-graph-coverage.json",
  misconceptions: "data/curriculum/ir/science/g1/misconceptions.json",
  assessment_contract: "data/curriculum/ir/science/g1/assessment-contract.json",
  assessment_coverage: "data/curriculum/ir/science/g1/assessment-coverage.json",
  assessment_items: "data/curriculum/ir/science/g1/assessment-items.json",
  assessment_quality_gate: "data/curriculum/ir/science/g1/assessment-quality-gate.json",
  teacher_review_package: "data/curriculum/ir/science/g1/teacher-review-package.json",
  review_decision_schema: "data/curriculum/ir/science/g1/review-decision-schema.json",
  review_revision_queue: "data/curriculum/ir/science/g1/review-revision-queue.json",
  runtime_gate: "data/curriculum/runtime/ir-science-g1-lifecycle-gate.json",
  catalog: "data/curriculum/ir/repository/catalog.json",
  grade1_batch: "data/curriculum/ir/repository/batches/grade-1-1405-1406.json",
};

const loaded = {};
const artifactEvidence = {};

for (const [name, relativePath] of Object.entries(artifacts)) {
  loaded[name] = readJson(relativePath);
  artifactEvidence[name] = {
    path: relativePath,
    sha256: sha256(relativePath),
    parse_status: "pass",
  };
}

assert(loaded.official_source.curriculum_id === "IR-SCIENCE-G1", "Official source curriculum mismatch");
assert(loaded.official_structure.curriculum_id === "IR-SCIENCE-G1", "Official structure curriculum mismatch");
assert(loaded.official_structure.section_count === 14, "Science section count must be 14");
assert(loaded.learning_graph.curriculum_id === "IR-SCIENCE-G1", "Learning graph curriculum mismatch");
assert(loaded.learning_graph.skill_count === 27, "Science skill count must be 27");
assert(loaded.learning_graph_coverage.covered_section_count === 14, "Learning graph must cover 14/14 lessons");
assert(loaded.misconceptions.misconception_count === 12, "Science misconception count must be 12");
assert(loaded.assessment_coverage.covered_skill_count === 27, "Assessment must cover 27/27 skills");
assert(loaded.assessment_coverage.traceable_lesson_count === 14, "Assessment must remain traceable to 14/14 lessons");
assert(loaded.assessment_quality_gate.summary.total_items === 54, "Quality gate must cover 54 items");
assert(loaded.assessment_quality_gate.summary.passed_items === 54, "Automated quality gate must pass 54/54 items");
assert(loaded.assessment_quality_gate.summary.failed_items === 0, "Automated quality gate must have zero failed items");
assert(loaded.teacher_review_package.summary.total_items === 54, "Teacher review package must cover 54 items");
assert(loaded.teacher_review_package.summary.teacher_review_complete === false, "Teacher review must remain incomplete until genuine review exists");
assert(loaded.review_decision_schema.summary.completed_decisions === 0, "Canonical review decisions must remain empty");
assert(loaded.review_revision_queue.summary.queued_items === 0, "Canonical revision queue must remain empty before real review");
assert(loaded.runtime_gate.curriculum_id === "IR-SCIENCE-G1", "Runtime gate curriculum mismatch");
assert(loaded.runtime_gate.default_activation === false, "Science runtime must remain fail-closed");
assert(loaded.runtime_gate.activation_policy.automated_activation_allowed === false, "Automated activation must remain blocked");
assert(loaded.runtime_gate.activation_policy.production_activation_allowed === false, "Production activation must remain blocked");

const grade1 = loaded.catalog.grades.find((entry) => entry.grade === 1);
assert(grade1, "Grade 1 missing from curriculum catalog");
const scienceCatalog = grade1.books.find((book) => book.curriculum_id === "IR-SCIENCE-G1");
assert(scienceCatalog, "Science missing from curriculum catalog");
assert(scienceCatalog.activation_allowed === false, "Catalog Science activation must remain false");
assert(scienceCatalog.runtime_state === "blocked_pending_qualified_review", "Catalog Science runtime state must remain blocked");

const batchScience = loaded.grade1_batch.books.find((book) => book.subject_id === "science");
assert(batchScience, "Science missing from Grade 1 batch");
assert(batchScience.activation_allowed === false, "Batch Science activation must remain false");
assert(batchScience.runtime_state === "blocked_pending_qualified_review", "Batch Science runtime state must remain blocked");

const mathG1 = grade1.books.find((book) => book.curriculum_id === "IR-MATH-G1");
assert(mathG1, "IR-MATH-G1 regression: missing from catalog");
const grade8 = loaded.catalog.grades.find((entry) => entry.grade === 8);
assert(grade8, "Grade 8 regression: missing from catalog");
const mathG8 = grade8.books.find((book) => book.curriculum_id === "IR-MATH-G8");
assert(mathG8, "IR-MATH-G8 regression: missing from catalog");
assert(mathG8.status === "active_existing", "IR-MATH-G8 regression: status changed");

const validatorRuns = [
  runValidator("scripts/curriculum/validate-ir-science-g1-runtime.cjs"),
  runValidator("scripts/curriculum/validate-ir-science-g1-discovery.cjs"),
];

for (const run of validatorRuns) {
  assert(run.status === "pass", `Validator failed: ${run.path}`);
}

const humanBlockers = [
  "genuine qualified Grade 1 teacher identity/reference not yet recorded",
  "genuine qualification evidence reference not yet recorded",
  "54/54 canonical teacher review decisions not yet completed by a qualified human",
  "human attestation not yet recorded",
  "accepted lifecycle state not yet established through genuine evidence",
];

const evidence = {
  schema_version: "1.0.0",
  curriculum_id: "IR-SCIENCE-G1",
  artifact_type: "release_readiness_evidence",
  evidence_label: REQUIRED_LABEL,
  automated_qa: {
    status: "pass",
    artifact_integrity: "pass",
    source_structure_provenance: "pass",
    learning_graph_integrity: "pass",
    assessment_integrity: "pass",
    runtime_fail_closed: "pass",
    discovery_registration: "pass",
    math_g1_regression_guard: "pass",
    math_g8_regression_guard: "pass",
  },
  counts: {
    lessons: 14,
    skills: 27,
    misconceptions: 12,
    assessment_items: 54,
    automated_quality_passed_items: 54,
    canonical_human_review_decisions: 0,
  },
  lifecycle: {
    genuine_qualified_human_review_complete: false,
    accepted_state: false,
    activation_allowed: false,
    production_activation_allowed: false,
    release_status: "engineering_ready_human_acceptance_blocked",
  },
  unresolved_human_blockers: humanBlockers,
  validator_runs: validatorRuns,
  artifacts: artifactEvidence,
  safety: {
    synthetic_or_automated_evidence_may_not_count_as_human_acceptance: true,
    real_learner_data_used: false,
    database_changed: false,
    vercel_changed: false,
    payment_changed: false,
    production_activated: false,
  },
};

fs.mkdirSync(path.dirname(evidencePath), { recursive: true });
fs.writeFileSync(evidencePath, JSON.stringify(evidence, null, 2) + "\n", "utf8");

console.log("PASS: IR-SCIENCE-G1 automated release-readiness QA complete.");
console.log("BLOCKED: genuine qualified-human review and acceptance still required.");
console.log(`EVIDENCE: ${path.relative(root, evidencePath)}`);
