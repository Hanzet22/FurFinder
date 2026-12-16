# Flutter dependency review — 2026-12-10

## Evidence source

The lockfile and graph were downloaded from GitHub Actions run 48250424092 (Flutter companion CI #43), whose artifact metadata identifies head commit `4c07339c8a8604724ff72eb7a82fd65656e9d577`. That job completed successfully, including dependency resolution, graph export, `flutter analyze` and `flutter test`.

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

The primary Flutter job continues to enforce the committed lockfile. A separate diagnostic job runs ordinary `flutter pub get` in an isolated runner and uploads the SDK-regenerated lockfile plus dependency graph for review; it does not commit or publish those files automatically. This keeps the enforcement failure visible while producing a valid candidate lockfile.

The exact-head run `49232871679` on commit `82c9ab69a24a5c4959298a5c90a7277baf4ce70e` failed at `flutter pub get --enforce-lockfile`: Pub reported a content-hash mismatch for `test_api` 0.7.14. Dependency graph export, analyze and tests were skipped.

The same run's diagnostic job exposed a separate workflow-script defect: the pub.dev version API response did not contain a top-level `name` field, so the diagnostic exited with `KeyError: 'name'` after downloading the archive. The job therefore did **not** complete its independent checksum comparison, and no conclusion about archive/CDN integrity can be drawn from that run.

The diagnostic now uses the known package coordinate (`test_api`) and the response's optional `version` field rather than assuming a top-level `name`. Its next run must report the registry SHA-256 and independently downloaded archive SHA-256. A mismatch must remain a hard diagnostic failure; it must not be bypassed by editing lockfile hashes or weakening enforcement.

Official behavior reference: Pub documents that `--enforce-lockfile` fails when a hosted package content hash differs, while ordinary `pub get` may refresh the lockfile hash after verifying the downloaded archive. See [Dart Pub get](https://dart.dev/tools/pub/cmd/pub-get) and [package content hashes](https://dart.dev/resources/glossary#pub-content-hash).

## Remaining work

- Run the corrected checksum diagnostic and inspect the exact archive SHA-256 comparison.
- If the registry and archive hashes match, isolate why Pub's own fetched bytes/cache path differs; if they do not, preserve the failure as a registry/archive integrity issue and do not accept a refreshed lockfile until independently explained.
- Regenerate the lockfile only with supported Pub tooling after the discrepancy is understood, then confirm exact-head `--enforce-lockfile`, analyze and tests pass.
- Complete transitive package license and notice review.
- Complete package-by-package advisory and maintenance review.
- Keep the mobile app read-only and public-API-only; do not add analytics, tracking, privileged Supabase access, or profile enrichment.
- No Supabase database operations, production deployment, or merge authorization are included in this review.


## 2026-12-16 diagnostic evidence retention

On head `10a6cb61f734c7c516f98ada6c17bdbbfd6a6624`, the corrected `refresh-lockfile-evidence` job completed successfully, including the independent `test_api` archive checksum step, cache repair, ordinary Pub resolution, dependency graph export, and artifact upload. The primary `analyze-and-test` job still failed at `flutter pub get --enforce-lockfile`; analyze and tests were skipped. The prior workflow uploaded lockfile and dependency graph artifacts, but did not persist the checksum comparison as a machine-readable file. The workflow now writes `pub-archive-checksum-report.json` containing the package/version, archive URL, registry SHA-256, downloaded SHA-256, and equality result, and includes it in the diagnostic artifact. This improves reviewability; it does not itself resolve the strict lockfile failure. Do not replace the committed lockfile until the report and Pub failure evidence are reconciled.
