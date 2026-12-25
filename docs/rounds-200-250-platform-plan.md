# Rounds 200–250 — Platform productization plan

Date: 2026-10-31  
Starting point: `5aed71a2cdfd6a76087ddbc47a8dc3ae5bed4005` on PR #22  
Working branch: `feat/furfinder-rounds-200-250-platform`

## Goal

Turn the existing public-directory web/PWA foundation into a more testable, documented and mobile-ready product. This is a 51-round roadmap, not a claim that all 51 rounds are already implemented.

## Round map

| Rounds | Workstream | Intended outcome | Release gate |
|---|---|---|---|
| 200–205 | API contract | OpenAPI 3.1 contract for existing list/detail routes; cursor and allowlist regression tests | Match actual handlers and public allowlist |
| 206–211 | Client integration | Typed API boundary, pagination/error behavior review, deep-link contract | No breaking API changes |
| 212–217 | UX/UI | Responsive discovery states, empty/error/stale/offline patterns, keyboard review | Manual browser and keyboard checks |
| 218–223 | Web quality | Browser E2E baseline and accessibility automation evaluation | Automation is not a WCAG conformance claim |
| 224–229 | PWA validation | Cache versioning, update lifecycle and offline privacy tests | API and moderator paths remain excluded |
| 230–235 | Data/search | Search workload benchmark design and reproducible synthetic fixtures | No production DDL or extension changes |
| 236–241 | Observability | Request IDs and privacy-safe telemetry design | Never log tokens, emails, private notes or report bodies |
| 242–246 | Mobile foundation | Flutter read-only app skeleton and public API repository boundary | No privileged credentials or moderator routes |
| 247–250 | Integration/governance | Dependency review, test matrix, risk register and handoff | Development and release gates remain separate |

## First implementation slice in this PR

- Add a machine-readable OpenAPI 3.1.1 contract for the existing public list and detail GET routes.
- Describe the actual filters, pagination envelope, listing public-field allowlist and current error statuses.
- Add dependency-free Node tests that validate the contract shape and ensure moderator/report routes are not accidentally documented as public.
- Keep API contract descriptive: it does not generate handlers, change runtime behavior, or prove live endpoint conformance.

## Safety and architecture boundaries

- Public entities and public-facing resources only.
- No attendee search, private group rosters, private contact details, home addresses, precise personal location, private messages or sensitive personal data.
- No public profiles for minors. Any future individual profile feature must be adults-only, voluntary and explicitly consented.
- No automatic publication from crawled sources; provenance and human moderation remain mandatory.
- No Supabase schema/migration/DDL or production data writes in this slice.
- No production deployment, promotion or merge authorization.

## Definition of done

A round is implemented only when the relevant code/config exists. It is tested only when the relevant automated checks pass. Preview-verified requires an exact-head deployment and recorded manual checks. Production approval remains a separate explicit decision.

## Current implementation status

- Added: privacy-safe observability design for rounds 236–241, covering request-scoped correlation, structured server events, bounded HTTP metrics, redaction tests, retention and access controls. Documentation only; no runtime telemetry, exporter, database changes or visitor tracking.
- Added: initial Flutter read-only companion foundation for rounds 242–246 under `mobile/`: HTTPS-only public API client, immutable allowlisted models, repository boundary, Explore states, cursor pagination, overlap-safe deduplication, retry and local detail navigation. No direct Supabase access, credentials or write methods.
- Added: Flutter CI for stable-channel dependency resolution, analyze and tests. The exact-head workflow must pass before the mobile slice is considered tested.
- Dependency reproducibility follow-up (#24): `mobile/pubspec.lock` is committed and the primary Flutter CI job uses `flutter pub get --enforce-lockfile`. Exact-head run `48495126405` failed because Pub detected a `test_api` 0.7.14 content-hash mismatch against current pub.dev metadata; analyze and tests were skipped. A separate push-only diagnostic job now regenerates a candidate lockfile using the Flutter SDK and uploads it for review without committing it automatically. Next: inspect that artifact, commit the SDK-generated lockfile, then verify the enforced job on the new exact head.
- Dependency research confirms official Dart/Flutter guidance: application projects should commit `pubspec.lock`; `--enforce-lockfile` fails if the lock is missing or not an exact valid resolution. See https://docs.flutter.dev/packages-and-plugins/dependency-management and https://dart.dev/tools/pub/cmd/pub-get.
- Pending within mobile rounds: reviewed lockfile, transitive dependency/license/advisory review, offline cache, localization, manual accessibility review, deep links and Android device smoke testing.
- Added: OpenAPI 3.1.1 contract and regression tests (rounds 200–205).
- Added: typed directory client and filter-aware cursor pagination review; explicit offline awareness and retry actions for list and detail failures (rounds 206–217).
- Added: source-level UX contract tests for pagination, abort-signal wiring, offline events, accessible dialog states and retry controls. These are not browser E2E tests.
- Added: service-worker lifecycle contract tests for cache version cleanup, activation, network-first navigation fallback and API/moderator exclusions. These are source-level checks, not browser offline runtime verification.
- Added: Playwright Chromium E2E suite with synthetic fixtures for public listing/detail, offline feedback, retry recovery and an axe scan artifact. The axe scan records findings; it does not claim zero violations or WCAG conformance.
- CI installs Chromium on Ubuntu 24.04 and runs the browser suite after unit tests and build. Manual preview verification remains pending.
- Added: deterministic synthetic public-listing fixture generator (1–100,000 records, seeded) using reserved example.org URLs and no personal fields; regression tests cover determinism, schema shape and bounds.
- Added: reproducible search workload matrix and measurement protocol. Actual EXPLAIN/ANALYZE execution against isolated local/staging data remains pending; no Supabase or production writes were made.
- Pending: manual keyboard/screen-reader checks, browser cache lifecycle/offline runtime tests, Flutter runtime/device verification and telemetry SDK.
- Deployment policy: Vercel deployment activity remains paused; no deployment, promotion or production release is authorized.


## 2026-12-21 dependency audit implementation checkpoint

Added a hosted Pub dependency audit utility at `scripts/audit_flutter_dependencies.py`, unit tests at `scripts/tests/test_audit_flutter_dependencies.py`, and the procedure/limitations in `docs/flutter-dependency-audit.md`. Flutter CI now tests the audit's report semantics, preserves the strict committed lockfile gate, runs Flutter analyze and tests, then fetches exact-version pub.dev license metadata and submits the hosted graph to OSV's batch API as ecosystem `Pub`. The JSON report is retained as a workflow artifact. Unknown license declarations, advisory IDs, pagination, or metadata/API failures fail the audit step. This is intentionally conservative and does not perform upgrades or legal license compatibility decisions.

The previously inspected Flutter #79 artifact confirms the existing graph shape only (32 hosted packages and 4 SDK packages); it predates this audit and must not be used to claim current license/advisory results. Latest branch head after audit implementation and documentation: `2f71e3fe0fee6e2eed8fab3a09fe9caa3c06eda6`. Exact-head Flutter PR run #92 and Web PR run #401 were in progress at the checkpoint. Continue by reviewing the generated audit report and test outcomes, then manually inspect upstream LICENSE/NOTICE texts and SDK notices. Offline-cache freshness/expiry/purge design remains behind this dependency/governance gate.


## 2026-12-23 verified archive-license evidence follow-up

The current exact-head audit run (Flutter PR run #100, head `6248db5639fff5f55189e28e7497a18275348fc5`) completed strict lockfile resolution, dependency graph export, Python audit unit tests, Flutter analyze and Flutter tests successfully. The audit then failed closed because the publisher-declared license expression field was absent for 31 of 32 hosted packages; the uploaded report is retained as evidence, not a compliance clearance. The independent refresh job succeeded.

Added bounded archive inspection to `scripts/audit_flutter_dependencies.py`: for each exact locked package version it uses the HTTPS archive URL and expected SHA-256 from pub.dev metadata, verifies the complete compressed archive, and reads only recognized LICENSE/COPYING/NOTICE candidates in memory. It imposes compressed archive, member-count, per-file and total-content bounds; never writes archive paths to disk; records path, text, byte count and SHA-256; and does not infer SPDX identifiers or treat raw text as legal clearance. Added unit coverage for successful extraction and oversized candidate handling. Updated the audit procedure and limitations.

New commits: `13550bd` (archive evidence implementation) and `f35c83c` (tests). Exact-head CI for these commits is not yet verified. The audit still fails closed for unknown publisher license declarations until humans review the collected source text and record a defensible disposition. No dependency upgrades, lockfile edits, database operations, production changes or deployments were made.


## 2026-12-24 archive-license evidence review

Downloaded and inspected Flutter PR run #107 artifact `flutter-dependency-evidence-51273971404` (artifact ID `17637941245`), generated at `2026-12-23T07:16:36Z` for source head `cd8521d8cc668a0bed2bffb1a8cf5cbd2c87e3c0`. The report contains 31 hosted Pub packages and four SDK packages. All 31 hosted package archives passed pub.dev archive SHA-256 verification and each contained a readable LICENSE file. The publisher-declared license field was absent for all 31; OSV returned zero advisory IDs and no pagination tokens for this run.

Compared the archive LICENSE text against the SPDX BSD-3-Clause matching guidance and the Apache License 2.0 canonical text. The 31 files have provisional text matches: 28 BSD-3-Clause and 3 Apache-2.0. This is a technical text-identification inventory only, not legal approval, publisher declaration, or a compatibility determination. Added `docs/flutter-license-evidence-review.md` with package/version, per-file SHA-256, evidence provenance, provisional match, and remaining review gates. The audit remains fail-closed; no automated license inference or gate bypass was added.

Exact-head Flutter PR run #107 on `cd8521d...`: strict lockfile resolution, dependency graph export, Python audit tests, Flutter analyze, Flutter tests and evidence upload passed; the external license/OSV audit failed as designed because publisher license metadata is absent. The independent lockfile refresh job passed. Exact-head Web PR run #417 succeeded. A documentation-only follow-up commit `e42730cc63c615149eb4fe6c5852f43a0bb9035c` added the provisional inventory. Push CI run #418 was in progress at the latest check; no PR-event run was returned for the new documentation commit. New exact-head checks are still required.

VibeRaven 2.0.2 static review at `cd8521d...` read 19 files and six migrations, reporting 0 critical, high, warning or info findings. This does not inspect or prove the live database. PR #23 remains open, Draft and unmerged; issue #24 remains open. No Supabase access, SQL/migration/DDL/RLS changes, production writes, deployment or personal-data discovery occurred. PostgreSQL FORGE-TS remains untouched.

Next: maintainers must confirm the provisional SPDX mappings, check package-level copyright and NOTICE obligations, review the four Flutter/Dart SDK notices, and decide whether to add a reviewed license-disposition manifest. Only after that review may the automated unknown-license gate be reconsidered. Offline-cache freshness/expiry/purge design remains behind the dependency/governance gate.


Research refinement (2026-12-24): Exa, Parallel and Firecrawl searches of official SPDX and Apache Foundation sources confirmed that BSD-3-Clause has permitted replaceable clause-3 variants and that Apache-2.0 section 4(d) propagates NOTICE attributions when the upstream work includes a NOTICE file. Updated the license evidence review with these nuances. No license gate was relaxed; exact-head checks for the documentation follow-up remain pending.


## 2026-12-24 CI path-filter correction

Inspection of `.github/workflows/flutter.yml` found that push triggers included dependency governance documentation, but pull-request path filters only included `mobile/**`, `scripts/**` and the workflow itself. This meant a docs-only dependency review could receive push CI without equivalent PR CI. Updated both path lists to include `docs/flutter-dependency-audit.md`, `docs/flutter-dependency-review.md`, `docs/flutter-license-evidence-review.md` and this roadmap. The change is workflow-only and does not alter app runtime or dependency resolution.

Commit: `7186d4d436f8f320cd3970b209776e6a7a500b90`. Exact-head push CI Web run #425 was queued at the latest check; no Flutter push run or PR-event run had yet been returned for this commit. Do not claim validation until the corresponding runs are retrieved and completed. PR #23 remains open, Draft and unmerged.

## 2026-12-25 Flutter/Dart SDK notice evidence implementation

The current PR head was rechecked before this change. On head `2f3208c7c91db46a2012d50baf33c1c3982be43b`, Web CI PR #428 and push #427 succeeded. Flutter PR #116 and push #115 completed with failure only at the hosted Pub license/OSV audit step; strict lockfile resolution, dependency graph export, audit report semantics, Flutter analyze and Flutter tests passed. The uploaded report contains 31 hosted packages, 31 readable archive LICENSE files, 31 unknown publisher-declared license expressions, zero returned OSV advisory IDs and no pagination tokens. This is not a license-compliance or vulnerability-free conclusion.

Added `scripts/inventory_flutter_sdk_notices.py` and unit tests to collect bounded, hash-addressed top-level notice evidence from the exact Flutter SDK and its bundled Dart SDK. The tool does not recurse, follow symlinks, infer SPDX identifiers or declare compliance. Flutter CI now runs the inventory and uploads `mobile/sdk-notice-report.json`; the new documentation path is included in both push and pull-request filters. The Pub unknown-license gate remains fail-closed.

New SDK notice inventory exact-head CI is pending. The generated SDK report has not yet been inspected. Manual SDK and package notice review remains open, as does maintainer/legal confirmation of the provisional package text matches. No Supabase/database operations, production changes, deployment or merge were performed.

## 2026-12-25 Flutter/Dart SDK package notice inventory refinement

Official Flutter documentation states that root LICENSE files from packages are collected into a NOTICES asset for the application. The Flutter FAQ also identifies the engine's `sky_engine/LICENSE`, while the Flutter tool source documents the bundled `bin/cache/pkg/sky_engine` cache path. The SDK inventory was therefore expanded beyond the two SDK roots to include the four SDK package roots represented by the current Flutter dependency graph: `packages/flutter`, `packages/flutter_test`, `packages/flutter_localizations`, and `bin/cache/pkg/sky_engine`.

The inventory requires readable root license evidence for all six roots (Flutter SDK, Dart SDK and four Flutter SDK packages), remains bounded to 1 MiB per file / 4 MiB total, and does not recurse, follow symlinks, infer license identifiers or declare compliance. Tests were expanded to cover all roots. The SDK report remains pending exact-head CI and manual inspection.

Official references: Flutter [FAQ](https://docs.flutter.dev/resources/faq), [LicenseRegistry implementation](https://github.com/flutter/flutter/blob/master/packages/flutter/lib/src/foundation/licenses.dart), [engine sky_engine LICENSE](https://github.com/flutter/flutter/blob/master/engine/src/flutter/sky/packages/sky_engine/LICENSE), and the documented [bundled sky_engine cache path](https://github.com/flutter/flutter/issues/18079).

The hosted Pub audit still fails closed for 31 packages with missing publisher-declared license expressions. No license approval or vulnerability-free claim is made. Issue #24 remains open.
