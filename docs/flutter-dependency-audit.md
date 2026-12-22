# Flutter dependency audit pipeline

## Scope

The locked Flutter graph exported by `flutter pub deps --json` is the sole input. The reviewed graph for PR #23 head `53496a2960c4caa306d81abfca673f9004d3b80c` contains 36 nodes: 32 hosted Pub packages and 4 Flutter SDK packages.

`scripts/audit_flutter_dependencies.py` inventories each hosted package at its exact resolved version. It reads the version-specific `pubspec.license`, package page and repository/homepage from the pub.dev version API, then submits the exact name/version pairs to OSV's batch API using ecosystem `Pub`.

The report is written to `mobile/dependency-audit-report.json` and uploaded with the Flutter dependency evidence artifact. No lockfile, package version, application source, or database is modified.

## CI behavior

The Flutter workflow runs the audit after dependency resolution, Python audit unit tests, Flutter analysis and Flutter tests. This ordering preserves useful Flutter test results even when the external metadata audit requires review.

The audit exits unsuccessfully when:
- a pub.dev metadata request fails or returns a different version;
- the OSV batch response is missing or does not align with the graph;
- OSV reports a pagination token (the result is incomplete);
- any hosted package has no declared license expression; or
- OSV returns one or more advisory IDs.

The JSON report is uploaded even when the audit step fails. An advisory is a review finding, not an automatic instruction to upgrade or suppress a package. Malformed OSV response shapes (a non-list `vulns` value or an advisory without a non-empty identifier) are rejected as incomplete evidence rather than silently omitted.

## Evidence interpretation and limitations

- pub.dev's `pubspec.license` is publisher-provided metadata. It is not independent legal advice or proof that a package's source tree contains the expected license text.
- SPDX expressions must be checked for compatibility with FurFinder's distribution model, and required license/NOTICE texts must be collected from upstream packages.
- A missing license field remains `unknown`; no license is inferred from repository badges, package names, or neighboring versions.
- OSV queries use exact locked versions and the documented Pub ecosystem. An empty OSV result means no matching indexed advisory was returned at retrieval time, not that a package is vulnerability-free.
- SDK packages are listed separately. Flutter and Dart SDK license/notice obligations require a separate SDK distribution review.
- Package maintenance, publisher provenance, repository activity, and transitive license compatibility still require human review. The automated report is evidence input, not a release attestation.

## Reproducible local checks

From the repository root:

```sh
python3 -m py_compile scripts/audit_flutter_dependencies.py
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
cd mobile
flutter pub get --enforce-lockfile
flutter pub deps --json > dependency-graph.json
python3 ../scripts/audit_flutter_dependencies.py --graph dependency-graph.json --output dependency-audit-report.json
flutter analyze
flutter test
```

The network audit contacts only the public pub.dev package-version API and OSV batch API. It does not enumerate community members, collect personal data, or access Supabase.

## Current status

The audit implementation and CI integration have been committed to the existing PR branch. Exact-head GitHub Actions must complete before any claim about the actual package-license coverage or advisory results is made. Issue #24 remains open until the generated report is reviewed, unknown licenses/advisories are resolved or explicitly dispositioned, upstream license notices are checked, and exact-head Flutter verification passes.
