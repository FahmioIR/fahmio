# M1.2.2 - Persian UI polish

## Goal

Polish the released M1.2.1 student runtime without changing learning-engine behavior.

## Product changes

- self-host Vazirmatn Variable through the Fontsource npm package;
- render dynamic counters, percentages, option numbers, identifiers, and curriculum text with Persian digits;
- localize runtime/mastery/review labels into Persian;
- redesign the student experience around a clearer question-first hierarchy;
- use lighter answer cards, clearer success/error states, stronger spacing, and a compact learning-state sidebar;
- preserve RTL semantics and responsive behavior.

## Boundaries

- no learning-engine algorithm change;
- no curriculum graph mutation;
- no accepted-skill claim;
- teacher review remains pending;
- no textbook content is copied or republished.

## Validation

- web typecheck;
- Next.js production build;
- Fontsource dependency/import guard;
- Persian numeral/localization source guard;
- existing Python tests and curriculum validator;
- GitHub Actions CI.
