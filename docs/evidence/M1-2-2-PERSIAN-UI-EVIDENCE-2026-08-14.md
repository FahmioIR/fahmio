# M1.2.2 evidence - Persian UI polish - 2026-08-14

This milestone responds to manual testing of the released M1.2.1 Student Runtime Demo.

Observed product feedback:
- runtime behavior passed manual testing;
- numeric presentation should use Persian digits;
- Persian typography needed a dedicated UI font;
- the page still looked like an internal prototype and required a clearer product hierarchy.

Implementation evidence:
- Vazirmatn Variable is installed as a pinned web dependency and imported from the app root;
- all dynamic educational text is passed through Persian-digit presentation helpers;
- counters and percentages use the `fa-IR` locale;
- mastery and review-state labels are localized for display;
- the student runtime layout is redesigned without changing backend contracts.

Release boundary:
- 54 source-aligned skills remain available at runtime;
- accepted skill count remains 0;
- teacher review remains pending;
- mastery remains the deterministic M1.2.1 baseline;
- M1.2.2 is a UI/localization milestone only.
