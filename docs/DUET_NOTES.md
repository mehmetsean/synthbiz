# Duet notes

One line per judgment call made during the December 2026 review.

- 2026-12-09: No CONTRIBUTING.md added. tests/test_license.py checks that the file does not exist, and the README says outside code contributions are not accepted.
- 2026-12-09: LICENSE, SECURITY.md and the CI badge already exist, so they were left as they are.
- 2026-12-09: anomalies.py line 198 (fall back to business_days when no work day is found) can never change the result, since it looks at the same span again. It is the one uncovered line left and was not touched.
- 2026-12-09: The Dependabot branches for codeql-action 4.39.4 and 4.39.5 have no PR and are already covered by main; left alone.
- 2026-12-09: hypothesis, pyyaml and pyarrow were not installed on the review machine, so the tests that need them ran only in CI.
