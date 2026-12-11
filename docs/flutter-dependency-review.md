# Flutter dependency review — 2026-12-10

## Evidence source

The lockfile and graph were downloaded from GitHub Actions run 48250424092 (Flutter companion CI #43), whose artifact metadata identifies head commit `4c07339c8a8604724ff72eb7a82fd65656e9d577`. That job completed successfully, including dependency resolution, graph export, `flutter analyze`, and `flutter test`.

The SDK-generated `mobile/pubspec.lock` was committed without hand-selecting package versions. The resolved graph contains 36 package nodes: 32 hosted packages and 4 Flutter SDK packages.

## Direct resolved dependencies

| Package | Resolved version | Declared constraint | Role |
|---|---:|---|---|
| http | 1.6.0 | ^1.2.2 | Runtime HTTP client |
| material_ui | 1.13.0 | ^1.12.0 | Flutter UI |
| flutter_lints | 5.0.0 | ^5.0.0 | Development lint rules |

Flutter SDK packages in the graph: `flutter`, `flutter_localizations`, `flutter_test`, and `sky_engine`. The lockfile records the SDK compatibility bounds emitted by Pub: Dart `>=3.13.0 <4.0.0`, Flutter `>=3.47.0`.

## License evidence

The official pub.dev package pages identify BSD-3-Clause for the direct hosted dependencies reviewed in this pass: `http` 1.6.0, `material_ui` 1.13.0, and `flutter_lints` 5.0.0.

This is not yet a complete transitive-license inventory. The remaining hosted transitive packages and Flutter SDK component notices still require a full attribution/notice review before distribution.

## Advisory review

The current OSV Pub ecosystem index and GitHub Advisory Database were searched. The surfaced `http` advisory GHSA-4rgh-jx4f-qfcq / CVE-2020-35669 affects versions before 0.13.3; the resolved `http` version is 1.6.0 and is outside that affected range.

This bounded index/search review is not a complete proof that every resolved package has no known vulnerability. The Flutter dependency resolver's advisory output on the pinned graph and a package-by-package advisory check remain required. No dependency upgrades or advisory suppressions were made.

## Reproducibility gate

The primary Flutter job continues to enforce the committed lockfile. A separate push-only diagnostic job now runs ordinary `flutter pub get` in an isolated runner and uploads the SDK-regenerated lockfile plus dependency graph for review; it does not commit or publish those files automatically. This keeps the enforcement failure visible while producing a valid candidate lockfile.

The exact-head run `48495126405` failed at `flutter pub get --enforce-lockfile`: Pub reported that the committed content hash for `test_api` 0.7.14 did not match the current pub.dev content. Consequently dependency graph export, analyze and tests were skipped. This is a lockfile integrity/registry metadata mismatch, not evidence of a Dart source or test failure. The companion Web CI run `48495126439` passed install, unit tests, build and Playwright E2E on the same head.

```sh
flutter pub get --enforce-lockfile
flutter pub deps --json > dependency-graph.json
flutter analyze
flutter test
```

The lockfile must be regenerated only by the supported Dart/Flutter Pub tooling. Any dependency constraint or SDK change must update the lockfile in the same reviewed change.

## Remaining work

- Regenerate the lockfile using the dedicated push-only Flutter SDK diagnostic job, inspect the resulting lockfile diff, then commit it and confirm `--enforce-lockfile` succeeds on the new exact head.
- Complete transitive package license and notice review.
- Complete package-by-package advisory and maintenance review.
- Keep the mobile app read-only and public-API-only; do not add analytics, tracking, privileged Supabase access, or profile enrichment.
- No Supabase database operations, production deployment, or merge authorization are included in this review.
