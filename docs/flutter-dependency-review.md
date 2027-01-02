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


## 2026-12-17 multi-package hash reconciliation

The latest exact-head Flutter PR run inspected for the previous head was run `49743962889` on commit `0bb53f0c2a805139f7a396b2fbcf672cf4d8cfb9` (Flutter 3.50.3 / Dart 3.14.3).

The diagnostic job succeeded. Its independent archive check for `test_api 0.7.14` reported identical values:
- pub.dev registry archive SHA-256: `0a10344e901e5b2e63819567951cb6a06673ed6b84f40462188ff5a0c41f371f`
- independently downloaded archive SHA-256: `0a10344e901e5b2e63819567951cb6a06673ed6b84f40462188ff5a0c41f371f`

This proves the tested test_api archive download matched the registry metadata in that run. It does **not** prove that all packages match, nor explain Pub's strict resolver result.

The primary job failed with the exact lockfile mismatch list:
- `http_parser 4.1.2`
- `test_api 0.7.14`
- `lints 5.1.1`

The diagnostic previously checked only test_api, leaving two reported packages unverified. The diagnostic was therefore expanded to independently compare (a) registry archive SHA-256, (b) downloaded archive SHA-256, and (c) the committed lockfile SHA-256 for all three packages. It writes a machine-readable report and fails if any archive or lockfile comparison differs. This is diagnostic-only; the committed lockfile has not been replaced, and strict enforcement remains enabled.

The lockfile refresh artifact from run `49743962889` was inspected. Its package versions and relevant lockfile hashes did not provide a demonstrated correction to the strict mismatch. No lockfile update was accepted from that artifact.

## 2026-12-17 next verification gate

- Run the expanded three-package checksum comparison on the new workflow head.
- Reconcile each package's registry hash, downloaded archive hash and committed lockfile hash.
- If all three match but Pub strict enforcement still rejects them, isolate Pub's own content-hash computation and the exact lockfile bytes/toolchain behavior before changing dependencies.
- Do not hand-edit hashes, suppress strict enforcement, or accept a lockfile refresh without an evidence-backed explanation.
- Require exact-head Flutter dependency resolution, analyze and tests to pass before closing issue #24.


## 2026-12-18 checksum reconciliation

The exact-head diagnostic from run `49998069288` exposed a specific committed lockfile defect. For `http_parser 4.1.2` and `lints 5.1.1`, the committed lockfile SHA-256 matched both pub.dev metadata and an independent archive download. For `test_api 0.7.14`, the registry and independently downloaded archive matched each other, but the committed lockfile hash differed: the digest characters around the `...67915...` / `...67951...` segment are transposed. This is direct evidence of a stale/incorrect committed hash for test_api, not evidence of a corrupt pub.dev archive.

The diagnostic previously stopped immediately when the committed lockfile hash differed, preventing its later supported `dart pub cache repair` and ordinary `flutter pub get` steps from generating a corrected candidate. The workflow now treats archive-vs-registry mismatch as a hard stop, but records lockfile-vs-registry mismatch and continues to the isolated SDK-generated refresh artifact. The primary `flutter pub get --enforce-lockfile` job remains strict and unchanged. The generated candidate must be reviewed and committed as a complete Pub-generated lockfile; no hash is hand-edited.

Next gate: inspect the refreshed artifact, confirm only expected resolved metadata changed, commit the SDK-generated lockfile, then require exact-head strict resolution, analyze and tests to pass.


## 2026-12-21 automated license/advisory audit

Added `scripts/audit_flutter_dependencies.py` and unit tests. The audit reads the exact hosted package names/versions from the Flutter SDK-exported dependency graph, retrieves each version's publisher-declared `pubspec.license` from pub.dev, and queries OSV in one batch using the supported `Pub` ecosystem. It emits `mobile/dependency-audit-report.json` with package-level provenance, declared license metadata, advisory IDs, unknown-license status, and pagination state.

The Flutter workflow now runs the Python audit unit tests, then Flutter analyze/tests, then the external metadata audit. The report is uploaded even if the audit step fails. Network/API errors, response misalignment, incomplete OSV pagination, unknown license declarations, or returned advisory IDs fail the audit step rather than producing a green compliance claim. No package was upgraded and no license was inferred. SDK packages are listed separately; Flutter/Dart SDK notices still need their own review.

The audit is an evidence collector, not a legal determination or a proof of zero vulnerabilities. Declared SPDX expressions and upstream LICENSE/NOTICE texts still need human compatibility review. The exact-head workflow triggered by these changes must be inspected before recording any package findings or closing issue #24.

Official references: [Dart pub deps](https://dart.dev/tools/pub/cmd/pub-deps), [OSV batch query](https://google.github.io/osv.dev/post-v1-querybatch/), and [OSV covered ecosystems](https://google.github.io/osv.dev/data/#covered-ecosystems).
