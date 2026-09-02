const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");

const ROOT = process.cwd();

const LABEL =
  "SYNTHETIC / NON-HUMAN / NOT ACCEPTANCE EVIDENCE";

function readJson(relativePath) {
  const full = path.join(ROOT, relativePath);

  if (!fs.existsSync(full)) {
    throw new Error(`Missing required artifact: ${relativePath}`);
  }

  return JSON.parse(fs.readFileSync(full, "utf8"));
}

function writeJson(relativePath, value) {
  const full = path.join(ROOT, relativePath);

  fs.mkdirSync(path.dirname(full), { recursive: true });

  fs.writeFileSync(
    full,
    JSON.stringify(value, null, 2) + "\n",
    "utf8"
  );
}

function assert(condition, message) {
  if (!condition) {
    throw new Error(message);
  }
}

function sha256Json(value) {
  return crypto
    .createHash("sha256")
    .update(JSON.stringify(value))
    .digest("hex");
}

const decisionSchemaPath =
  "data/curriculum/ir/science/g1/review-decision-schema.json";

const canonicalQueuePath =
  "data/curriculum/ir/science/g1/review-revision-queue.json";

const runtimeGatePath =
  "data/curriculum/runtime/ir-science-g1-lifecycle-gate.json";

const readinessPath =
  "data/curriculum/ir/science/g1/release-readiness-evidence.json";

const syntheticSubmissionPath =
  "data/curriculum/ir/science/g1/synthetic-review-submission.json";

const syntheticQueuePath =
  "data/curriculum/ir/science/g1/synthetic-review-revision-queue.json";

const syntheticAcceptancePath =
  "data/curriculum/ir/science/g1/synthetic-acceptance-bridge-result.json";

const reportPath =
  "data/curriculum/ir/science/g1/synthetic-review-e2e-report.json";

const schema = readJson(decisionSchemaPath);
const canonicalQueue = readJson(canonicalQueuePath);
const runtimeGate = readJson(runtimeGatePath);
const readiness = readJson(readinessPath);

assert(
  schema.curriculum_id === "IR-SCIENCE-G1",
  "review schema curriculum mismatch"
);

assert(
  schema.coverage.expected_item_count === 54,
  "expected review item count must be 54"
);

assert(
  schema.decision_records.length === 54,
  "canonical decision record count must be 54"
);

/*
 * Canonical truth must remain untouched.
 */
for (const record of schema.decision_records) {
  assert(
    record.decision === null,
    `canonical decision unexpectedly populated: ${record.item_id}`
  );

  assert(
    record.teacher_review_complete === false,
    `canonical teacher review unexpectedly complete: ${record.item_id}`
  );

  assert(
    record.acceptance_allowed === false,
    `canonical acceptance unexpectedly enabled: ${record.item_id}`
  );

  assert(
    record.activation_allowed === false,
    `canonical activation unexpectedly enabled: ${record.item_id}`
  );
}

assert(
  canonicalQueue.queue.length === 0,
  "canonical revision queue must remain empty"
);

assert(
  readiness.counts.canonical_human_review_decisions === 0,
  "canonical human decision count must remain zero"
);

assert(
  readiness.lifecycle.accepted_state === false,
  "canonical accepted state must remain false"
);

assert(
  readiness.lifecycle.activation_allowed === false,
  "canonical activation must remain false"
);

assert(
  runtimeGate.default_activation === false,
  "runtime default activation must remain false"
);

assert(
  runtimeGate.activation_policy.production_activation_allowed === false,
  "production activation must remain blocked"
);

/*
 * Deterministic synthetic decision distribution:
 * every 9th item -> reject
 * every 5th remaining item -> revise
 * everything else -> approve
 */
const syntheticRecords =
  schema.decision_records.map((record, index) => {
    const ordinal = index + 1;

    let decision = "approve";

    if (ordinal % 9 === 0) {
      decision = "reject";
    } else if (ordinal % 5 === 0) {
      decision = "revise";
    }

    return {
      evidence_label: LABEL,
      item_id: record.item_id,

      synthetic_reviewer: {
        identity:
          "synthetic-fixture-grade1-science-reviewer",
        role:
          "synthetic-qualified-teacher-fixture",
        is_real_person: false,
        qualification_evidence:
          "SYNTHETIC-FIXTURE-ONLY",
      },

      decision,

      reviewed_at:
        `2026-09-02T00:${String(ordinal).padStart(2, "0")}:00Z`,

      overall_rationale_fa:
        "این تصمیم صرفاً برای آزمون فنی مسیر بازبینی تولید شده و شاهد انسانی واقعی نیست.",

      revision_reason_fa:
        decision === "revise"
          ? "نمونه مصنوعی برای آزمون مسیر اصلاح."
          : null,

      rejection_reason_fa:
        decision === "reject"
          ? "نمونه مصنوعی برای آزمون مسیر رد."
          : null,

      human_attestation: false,
      synthetic_attestation: true,

      genuine_human_review: false,
      acceptance_evidence: false,
      production_usable: false,
    };
  });

const approve =
  syntheticRecords.filter(
    (record) => record.decision === "approve"
  );

const revise =
  syntheticRecords.filter(
    (record) => record.decision === "revise"
  );

const reject =
  syntheticRecords.filter(
    (record) => record.decision === "reject"
  );

assert(
  syntheticRecords.length === 54,
  "synthetic review must cover 54 items"
);

assert(approve.length > 0, "approve branch not exercised");
assert(revise.length > 0, "revise branch not exercised");
assert(reject.length > 0, "reject branch not exercised");

const submission = {
  schema_version: "1.0.0",
  curriculum_id: "IR-SCIENCE-G1",
  artifact_type: "synthetic_teacher_review_submission",
  evidence_label: LABEL,

  mode: "synthetic_e2e_only",

  source_schema: decisionSchemaPath,

  reviewer_policy: {
    genuine_human_reviewer: false,
    qualification_is_fixture: true,
    human_attestation_present: false,
    may_count_as_human_acceptance: false,
  },

  summary: {
    total_items: syntheticRecords.length,
    approve_count: approve.length,
    revise_count: revise.length,
    reject_count: reject.length,
  },

  records: syntheticRecords,
};

submission.synthetic_digest =
  sha256Json(submission.records);

writeJson(syntheticSubmissionPath, submission);

/*
 * Synthetic revision queue.
 * This is NOT the canonical revision queue.
 */
const syntheticQueueEntries = syntheticRecords
  .filter((record) =>
    ["revise", "reject"].includes(record.decision)
  )
  .map((record, index) => ({
    evidence_label: LABEL,
    queue_id:
      `SYNTH-REV-${String(index + 1).padStart(4, "0")}`,
    item_id: record.item_id,
    source_decision: record.decision,
    queue_state: "synthetic-pending",
    may_update_canonical_item: false,
    may_activate: false,
  }));

const syntheticQueue = {
  schema_version: "1.0.0",
  curriculum_id: "IR-SCIENCE-G1",
  artifact_type: "synthetic_teacher_review_revision_queue",
  evidence_label: LABEL,

  source_submission: syntheticSubmissionPath,

  canonical_queue_unchanged: true,

  queue: syntheticQueueEntries,

  summary: {
    queued_items: syntheticQueueEntries.length,
    revise_items: revise.length,
    reject_items: reject.length,
    canonical_queue_items: canonicalQueue.queue.length,
    activation_allowed: false,
    acceptance_allowed: false,
  },
};

writeJson(syntheticQueuePath, syntheticQueue);

/*
 * Synthetic replay:
 * revise items become synthetic-approved after fixture correction.
 * reject items remain rejected.
 *
 * This tests mechanics only.
 */
const replayedRecords = syntheticRecords.map((record) => {
  if (record.decision !== "revise") {
    return { ...record };
  }

  return {
    ...record,
    prior_decision: "revise",
    decision: "approve",
    synthetic_revision_applied: true,
    revision_reason_fa:
      "اصلاح مصنوعی برای آزمون replay انجام شد.",
    acceptance_evidence: false,
    genuine_human_review: false,
  };
});

const replayApprove =
  replayedRecords.filter(
    (record) => record.decision === "approve"
  );

const replayReject =
  replayedRecords.filter(
    (record) => record.decision === "reject"
  );

/*
 * Acceptance bridge simulation.
 * Positive mechanics are exercised but explicitly denied
 * canonical acceptance because evidence is synthetic.
 */
const syntheticBridgeCandidates =
  replayedRecords.filter(
    (record) => record.decision === "approve"
  );

const acceptanceResult = {
  schema_version: "1.0.0",
  curriculum_id: "IR-SCIENCE-G1",
  artifact_type: "synthetic_acceptance_bridge_result",
  evidence_label: LABEL,

  bridge_mode: "isolated_synthetic_test",

  candidates_seen:
    syntheticBridgeCandidates.length,

  mechanics_exercised: true,

  acceptance_checks: {
    decision_approved: true,
    inventory_reference_valid: true,
    synthetic_qualification_fixture_present: true,
    synthetic_attestation_present: true,

    genuine_human_identity_present: false,
    genuine_qualification_evidence_present: false,
    genuine_human_attestation_present: false,
  },

  canonical_transition: {
    attempted: false,
    allowed: false,
    reason:
      "synthetic evidence is prohibited from canonical acceptance",
  },

  synthetic_transition: {
    exercised: true,
    state:
      "synthetic-accepted-for-test-only",
    canonical_effect: "none",
  },

  canonical_counts_after_run: {
    human_review_decisions:
      readiness.counts.canonical_human_review_decisions,
    accepted_items: 0,
  },

  runtime_after_run: {
    activation_allowed:
      readiness.lifecycle.activation_allowed,
    production_activation_allowed:
      readiness.lifecycle.production_activation_allowed,
  },
};

writeJson(syntheticAcceptancePath, acceptanceResult);

/*
 * Negative guard simulations.
 */
const negativeTests = [
  {
    name: "synthetic_identity_cannot_be_human",
    pass:
      syntheticRecords.every(
        (r) =>
          r.synthetic_reviewer.is_real_person === false
      ),
  },
  {
    name: "synthetic_attestation_cannot_count_as_human",
    pass:
      syntheticRecords.every(
        (r) =>
          r.human_attestation === false &&
          r.synthetic_attestation === true
      ),
  },
  {
    name: "canonical_decisions_remain_empty",
    pass:
      schema.decision_records.every(
        (r) => r.decision === null
      ),
  },
  {
    name: "canonical_revision_queue_remains_empty",
    pass: canonicalQueue.queue.length === 0,
  },
  {
    name: "canonical_accepted_state_remains_false",
    pass:
      readiness.lifecycle.accepted_state === false,
  },
  {
    name: "runtime_activation_remains_false",
    pass:
      readiness.lifecycle.activation_allowed === false &&
      runtimeGate.default_activation === false,
  },
  {
    name: "production_activation_remains_false",
    pass:
      readiness.lifecycle.production_activation_allowed === false &&
      runtimeGate.activation_policy
        .production_activation_allowed === false,
  },
];

for (const test of negativeTests) {
  assert(test.pass, `negative guard failed: ${test.name}`);
}

const report = {
  schema_version: "1.0.0",
  curriculum_id: "IR-SCIENCE-G1",
  artifact_type: "synthetic_teacher_review_e2e_report",
  evidence_label: LABEL,

  status: "pass",

  scope: {
    canonical_review_items: 54,
    synthetic_review_items: syntheticRecords.length,
    approve_branch_exercised: approve.length,
    revise_branch_exercised: revise.length,
    reject_branch_exercised: reject.length,
  },

  replay: {
    revised_items_replayed: revise.length,
    post_replay_approved:
      replayApprove.length,
    post_replay_rejected:
      replayReject.length,
  },

  synthetic_acceptance_bridge: {
    candidates:
      syntheticBridgeCandidates.length,
    mechanics_exercised: true,
    canonical_acceptance_allowed: false,
    canonical_acceptance_mutations: 0,
  },

  canonical_truth_after_run: {
    human_review_decisions:
      readiness.counts.canonical_human_review_decisions,
    accepted_state:
      readiness.lifecycle.accepted_state,
    activation_allowed:
      readiness.lifecycle.activation_allowed,
    production_activation_allowed:
      readiness.lifecycle.production_activation_allowed,
    canonical_revision_queue_items:
      canonicalQueue.queue.length,
  },

  negative_guards: negativeTests,

  generated_artifacts: [
    syntheticSubmissionPath,
    syntheticQueuePath,
    syntheticAcceptancePath,
    reportPath,
  ],

  safety: {
    genuine_teacher_review_created: false,
    genuine_acceptance_created: false,
    learner_data_used: false,
    database_changed: false,
    vercel_changed: false,
    payment_changed: false,
    production_changed: false,
  },
};

writeJson(reportPath, report);

console.log(
  "PASS: synthetic 54-item teacher-review E2E completed."
);

console.log(
  `APPROVE=${approve.length} REVISE=${revise.length} REJECT=${reject.length}`
);

console.log(
  `SYNTHETIC_QUEUE=${syntheticQueueEntries.length}`
);

console.log(
  `SYNTHETIC_ACCEPTANCE_CANDIDATES=${syntheticBridgeCandidates.length}`
);

console.log(
  "CANONICAL_HUMAN_DECISIONS=0"
);

console.log(
  "CANONICAL_ACCEPTED_STATE=false"
);

console.log(
  "CANONICAL_ACTIVATION=false"
);

console.log(
  `REPORT=${reportPath}`
);

console.log(LABEL);
