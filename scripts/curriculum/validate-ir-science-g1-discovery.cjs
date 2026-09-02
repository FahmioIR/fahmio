const fs = require("node:fs");
const path = require("node:path");

const root = process.cwd();

function readJson(relativePath) {
  const fullPath = path.join(root, relativePath);

  if (!fs.existsSync(fullPath)) {
    throw new Error(`Missing artifact: ${relativePath}`);
  }

  return JSON.parse(fs.readFileSync(fullPath, "utf8"));
}

function assert(condition, message) {
  if (!condition) {
    throw new Error(message);
  }
}

const catalogPath =
  "data/curriculum/ir/repository/catalog.json";

const batchPath =
  "data/curriculum/ir/repository/batches/grade-1-1405-1406.json";

const catalog = readJson(catalogPath);
const batch = readJson(batchPath);

const grade1 = catalog.grades.find(
  (entry) => entry.grade === 1
);

assert(grade1, "Grade 1 missing from catalog");

const science = grade1.books.find(
  (book) => book.curriculum_id === "IR-SCIENCE-G1"
);

assert(science, "IR-SCIENCE-G1 missing from catalog");

const batchScience = batch.books.find(
  (book) => book.subject_id === "science"
);

assert(batchScience, "Science missing from Grade 1 batch");

const requiredCatalogArtifacts = [
  "source_record",
  "structure_record",
  "graph_contract",
  "learning_graph",
  "coverage_report",
  "misconceptions",
  "assessment_items",
  "assessment_quality_gate",
  "teacher_review_package",
  "review_decision_schema",
  "review_revision_queue",
  "runtime_gate",
];

for (const field of requiredCatalogArtifacts) {
  assert(
    typeof science[field] === "string",
    `Catalog Science missing ${field}`
  );

  readJson(science[field]);
}

const requiredBatchArtifacts = [
  "source_record",
  "structure_record",
  "graph_contract",
  "learning_graph",
  "coverage_report",
  "runtime_gate",
];

for (const field of requiredBatchArtifacts) {
  assert(
    typeof batchScience[field] === "string",
    `Batch Science missing ${field}`
  );

  readJson(batchScience[field]);
}

assert(
  science.runtime_state ===
    "blocked_pending_qualified_review",
  "Catalog Science runtime state must remain blocked"
);

assert(
  batchScience.runtime_state ===
    "blocked_pending_qualified_review",
  "Batch Science runtime state must remain blocked"
);

assert(
  science.activation_allowed === false,
  "Catalog Science activation must remain false"
);

assert(
  batchScience.activation_allowed === false,
  "Batch Science activation must remain false"
);

const runtimeGate = readJson(science.runtime_gate);

assert(
  runtimeGate.curriculum_id === "IR-SCIENCE-G1",
  "Science runtime gate identity mismatch"
);

assert(
  runtimeGate.default_activation === false,
  "Science runtime must remain fail-closed"
);

assert(
  runtimeGate.activation_policy?.automated_activation_allowed === false,
  "Science automated activation must remain blocked"
);

assert(
  runtimeGate.activation_policy?.production_activation_allowed === false,
  "Science production activation must remain blocked"
);

/*
 * Regression guards:
 * preserve existing Mathematics Grade 1 and Grade 8 discovery.
 */
const mathG1 = grade1.books.find(
  (book) => book.curriculum_id === "IR-MATH-G1"
);

assert(mathG1, "IR-MATH-G1 regression: missing");

assert(
  mathG1.learning_graph ===
    "data/curriculum/ir/math/g1/learning-graph.json",
  "IR-MATH-G1 regression: discovery changed"
);

const grade8 = catalog.grades.find(
  (entry) => entry.grade === 8
);

assert(grade8, "Grade 8 regression: missing");

const mathG8 = grade8.books.find(
  (book) => book.curriculum_id === "IR-MATH-G8"
);

assert(mathG8, "IR-MATH-G8 regression: missing");

assert(
  mathG8.status === "active_existing",
  "IR-MATH-G8 regression: status changed"
);

console.log(
  "PASS: IR-SCIENCE-G1 discovery registered and fail-closed."
);
console.log(
  "PASS: IR-MATH-G1 and IR-MATH-G8 discovery preserved."
);
