const fs = require("node:fs");
const path = require("node:path");

const root = process.cwd();

function readJson(relativePath) {
  const fullPath = path.join(root, relativePath);

  if (!fs.existsSync(fullPath)) {
    throw new Error(`Missing required artifact: ${relativePath}`);
  }

  return JSON.parse(fs.readFileSync(fullPath, "utf8"));
}

function fail(message) {
  console.error(`FAIL: ${message}`);
  process.exitCode = 1;
}

const gatePath =
  "data/curriculum/runtime/ir-science-g1-lifecycle-gate.json";

const gate = readJson(gatePath);

if (gate.curriculum_id !== "IR-SCIENCE-G1") {
  fail("runtime gate curriculum_id must be IR-SCIENCE-G1");
}

if (gate.default_activation !== false) {
  fail("runtime gate must default to activation=false");
}

if (gate.requires_audit_event !== true) {
  fail("runtime gate must require an audit event");
}

if (gate.activation_policy?.mode !== "fail-closed") {
  fail("runtime gate must use fail-closed mode");
}

if (gate.activation_policy?.automated_activation_allowed !== false) {
  fail("automated activation must remain disabled");
}

if (gate.activation_policy?.production_activation_allowed !== false) {
  fail("production activation must remain disabled");
}

const requiredStates = ["teacher-reviewed", "accepted"];

for (const state of requiredStates) {
  if (!gate.allowed_states?.includes(state)) {
    fail(`missing allowed reviewed state: ${state}`);
  }
}

const forbiddenStates = [
  "source-aligned",
  "draft",
  "diagnostic_practice_draft",
];

for (const state of forbiddenStates) {
  if (!gate.forbidden_states?.includes(state)) {
    fail(`missing forbidden pre-review state: ${state}`);
  }
}

const artifactEntries = Object.entries(gate.artifacts ?? {});

if (artifactEntries.length === 0) {
  fail("runtime gate has no bound artifacts");
}

for (const [name, relativePath] of artifactEntries) {
  try {
    readJson(relativePath);
  } catch (error) {
    fail(`${name}: ${error.message}`);
  }
}

const learningGraph = readJson(
  "data/curriculum/ir/science/g1/learning-graph.json"
);

const misconceptions = readJson(
  "data/curriculum/ir/science/g1/misconceptions.json"
);

const assessments = readJson(
  "data/curriculum/ir/science/g1/assessment-items.json"
);

const qualityGate = readJson(
  "data/curriculum/ir/science/g1/assessment-quality-gate.json"
);

const reviewDecision = readJson(
  "data/curriculum/ir/science/g1/review-decision-schema.json"
);

const teacherReview = readJson(
  "data/curriculum/ir/science/g1/teacher-review-package.json"
);

const failClosedArtifacts = [
  ["learning graph", learningGraph],
  ["misconceptions", misconceptions],
  ["assessment items", assessments],
  ["assessment quality gate", qualityGate],
  ["review decision", reviewDecision],
  ["teacher review package", teacherReview],
];

for (const [name, artifact] of failClosedArtifacts) {
  if (artifact.activation_allowed === true) {
    fail(`${name} unexpectedly allows activation`);
  }
}

if (reviewDecision.automated_activation_allowed === true) {
  fail("review decision unexpectedly allows automated activation");
}

if (process.exitCode) {
  console.error(
    "IR-SCIENCE-G1 runtime validation failed closed."
  );
  process.exit(process.exitCode);
}

console.log(
  "PASS: IR-SCIENCE-G1 runtime contract is fail-closed and artifact-bound."
);
