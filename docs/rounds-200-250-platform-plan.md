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
- Dependency reproducibility follow-up (#24): `mobile/pubspec.lock` is committed and the primary Flutter CI job uses `flutter pub get --enforce-lockfile`. Historical Pub content-hash mismatches were resolved through SDK-generated lockfile evidence and exact-head checks; keep the strict gate active.
- Pending within mobile rounds: reviewed dependency inventory, transitive license/advisory review, offline cache, localization, manual accessibility review, deep links and Android device smoke testing.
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

Added a hosted Pub dependency audit utility at `scripts/audit_flutter_dependencies.py`, unit tests at `scripts/tests/test_audit_flutter_dependencies.py`, and the procedure/limitations in `docs/flutter-dependency-audit.md`. Flutter CI tests the audit's report semantics, preserves the strict committed lockfile gate, runs Flutter analyze and tests, then fetches exact-version pub.dev license metadata and submits the hosted graph to OSV's batch API as ecosystem `Pub`. The JSON report is retained as a workflow artifact. Unknown license declarations, advisory IDs, pagination, or metadata/API failures fail the audit step. This is intentionally conservative and does not perform upgrades or legal license compatibility decisions.

## 2026-12-23 verified archive-license evidence follow-up

Flutter exact-head CI passed strict lockfile resolution, dependency graph export, Python audit tests, Flutter analyze and Flutter tests before the external audit failed closed because publisher-declared license expressions were absent for 31 hosted packages. Added bounded exact-version archive inspection: verify pub.dev archive SHA-256, inspect only LICENSE/COPYING/NOTICE candidates in memory, apply archive/member/file/total bounds, record raw text and hashes, and never infer SPDX identifiers. Added tests and documentation. The audit remains fail-closed pending human license identification and compatibility review.

## 2026-12-24 archive-license evidence review

The exact-head dependency artifact contained 31 hosted packages and four SDK packages. All 31 hosted archives passed pub.dev SHA-256 verification and contained readable LICENSE files. Publisher-declared license metadata was absent for all 31; OSV returned zero advisory IDs and no pagination tokens for that run. A provisional text-match inventory records 28 BSD-3-Clause and 3 Apache-2.0 candidates, but these are not legal approval, publisher declarations or compatibility decisions. Package copyright and NOTICE obligations remain under human review.

## 2026-12-25 Flutter/Dart SDK notice inventory implementation

Added `scripts/inventory_flutter_sdk_notices.py` and tests to collect bounded, hash-addressed raw evidence from the Flutter SDK, bundled Dart SDK and four Flutter SDK package roots. The inventory does not recurse, follow symlinks, infer SPDX identifiers or declare compliance. Flutter CI uploads `mobile/sdk-notice-report.json` with the dependency evidence. The hosted Pub unknown-license gate remains fail-closed.

## 2026-12-26 SDK inventory correction

Inspected exact-head Flutter PR run #139 for head `332f948b15081769adcc89fe445e1d5b1336e6ec`. Strict lockfile resolution, dependency graph export, Python audit tests, Flutter analyze and Flutter tests passed. The hosted Pub license/OSV audit failed closed with 31 unknown publisher-declared license expressions. The SDK notice step also failed, and its uploaded report identified the specific cause: `sky_engine/LICENSE` is 1,331,982 bytes, exceeding the previous 1 MiB per-file cap; the Flutter SDK root, Dart SDK root and Flutter framework package LICENSE files were readable. No top-level license candidate was found in `flutter_test` or `flutter_localizations`.

Official Flutter guidance says the framework is BSD-3-Clause, engine dependencies are listed in `sky_engine/LICENSE`, and the Flutter tool collects root LICENSE files from packages that provide them into the app's NOTICES asset. The inventory was corrected accordingly:
- Raise the per-file bound to 2 MiB while retaining the 4 MiB total bound.
- Require readable evidence from Flutter SDK, bundled Dart SDK, Flutter framework package and sky_engine roots.
- Report `flutter_test` and `flutter_localizations` package-root status separately; absence of a root candidate is explicit, not treated as a license inference or a required-root failure.
- Add regression coverage for the large sky_engine license and optional package roots.
- Update the SDK notice review to explain the observed failure and new semantics.

Commits for this focused correction: `b46f31c` (inventory behavior), `ed4ad30` (regression tests), `0976c98` (SDK notice review). Exact-head CI for these commits is pending. The prior Flutter PR run #139 and push #138 failed only at the hosted Pub audit and SDK inventory gates; the web PR #453 and push #452 succeeded. No license approval or vulnerability-free claim is made. Maintainer/legal confirmation of the provisional package text matches and package NOTICE obligations remains outstanding.

## Remaining priority

1. Verify exact-head Flutter CI for the SDK inventory correction and inspect the new SDK notice artifact.
2. Complete maintainer review of the 31 hosted package LICENSE/NOTICE texts, provisional SPDX text matches, copyright and attribution obligations.
3. Keep issue #24 open and the Pub audit gate fail-closed until the review is recorded.
4. Then resume offline-cache freshness, expiry, stale-data behavior and purge design.
5. Keep browser offline runtime checks, manual accessibility/device checks and isolated synthetic EXPLAIN/ANALYZE work as separate release gates.

No Supabase operations, SQL, migrations, DDL, RLS changes, production writes, deployment, merge or personal-data discovery occurred during this milestone. PostgreSQL FORGE-TS remains strictly untouched.


## 2026-12-27 license evidence review tooling

Inspected exact-head Flutter PR run #147 and push run #146 for `4ff74a16496acc4cab13cf981d2201ad079a7950`. Strict lockfile resolution, dependency graph export, Python audit report semantics, Flutter analyze and Flutter tests passed. The hosted Pub audit remained failed closed because all 31 hosted packages lacked publisher-declared license expressions; it returned zero advisory IDs and no OSV pagination tokens. The corrected SDK inventory succeeded: all four required roots were readable, including `sky_engine/LICENSE` (1,331,982 bytes); the optional flutter_test and flutter_localizations roots had no top-level license candidate. Web PR #461 and push #460 passed.

Added exact SHA-256 license-text grouping to the audit report, with package/version/path provenance and no SPDX inference. Added regression tests for duplicate text grouping and exclusion of unreadable/non-UTF-8 evidence. Exact-head CI is required for these follow-up commits; no result is claimed yet. Maintainer/legal disposition, package NOTICE obligations and distribution compatibility remain unresolved. Issue #24 remains open; PR #23 remains Draft and unmerged.

## 2026-12-28 OSV batch pagination correction

Rechecked PR #23, Issue #24, branch head, and exact-head workflows. The PR branch head was `eb19b51a44e8fc7624ef286d482a84c9d4e1d379`; Flutter PR run #155 failed only at the hosted dependency audit gate, while lockfile enforcement, dependency graph export, Python audit semantics tests, Flutter analyze, Flutter tests, SDK notice inventory and evidence upload succeeded. Web PR run #469 succeeded. The audit code recorded OSV next_page_token values but did not follow them, so a paginated response could have been incomplete despite the report exposing a pagination warning.

Implemented per-query OSV querybatch pagination: follow-up requests contain only pending package queries with their own page_token; result ordering is mapped back to the original dependency index; advisory IDs are deduplicated per package; malformed or misaligned responses, repeated tokens and more than 100 follow-up pages fail closed. Added regression tests for multiple pages, subset-only follow-ups, deduplication, repeated tokens, page bounds and malformed follow-up alignment. Documented the behavior against the official OSV API contract. No dependencies or lockfile changed. Exact-head CI is required before this change is considered tested.

Next: inspect exact-head Flutter CI and dependency report; finish human license/NOTICE and distribution-compatibility review for the 31 hosted packages; then begin offline-cache freshness, expiry, stale-data and purge design. Issue #24 remains open. PR #23 remains Draft and unmerged. No Supabase/database operations, deployment or production changes; PostgreSQL FORGE-TS remains untouched.


## 2026-12-29 offline-cache policy design

Rechecked the live repository, PR #23, Issue #24, feature branch and exact-head GitHub Actions. PR #23 remains open/Draft/unmerged; branch head before this design commit was `94a59f14a957e21a1dfc374aabd6827226048037`. Exact-head Web PR run #479 succeeded. Flutter PR run #165 completed with failure only at the hosted Pub license gate: strict lockfile resolution, dependency graph export, Python audit tests, Flutter analyze/tests, SDK notice inventory and evidence upload succeeded. The generated report contained 31 hosted packages, 31 readable LICENSE files, 31 unknown publisher-declared license expressions, 0 returned OSV advisory IDs, and no remaining pagination tokens. SDK notice evidence contained six readable files (1,342,504 bytes); all four required roots were present. This does not establish license compliance or absence of vulnerabilities.

Inspected the current Flutter API client, repository and allowlisted listing models. The repository still delegates directly to the HTTPS-only GET client; there is no cache adapter, freshness metadata, or persistence behavior. Added `docs/flutter-offline-cache-policy.md` as a design-only proposal. It defines organization/community/convention/resource and public-service eligibility, excludes individual profiles (including the unresolved `artist` category until the API can distinguish a service from a person), prohibits caching private/moderator/submission data, proposes bounded freshness/stale windows and storage limits, defines explicit purge and stale-fallback rules, and sequences implementation behind the dependency review. No cache runtime code or storage dependency was added.

The new design is not a release decision. Confirm actual public API cache headers and validator support before implementing persistence. The Pub license review remains blocked on maintainer/legal disposition for the 31 unknown publisher declarations and package NOTICE obligations. Issue #24 stays open and the audit remains fail-closed. No database access, SQL, migrations, deployment, production changes, personal-data discovery or merge occurred; PostgreSQL FORGE-TS remains untouched.


### 2026-12-29 HTTP cache semantics refinement

Refined the offline-cache policy against RFC 9111 and the Flutter path_provider API. The design now explicitly distinguishes `no-store`, `private`, `no-cache`, `must-revalidate`, `max-age`, ETag and Last-Modified semantics. The proposed app policy is deliberately stricter than RFC permission for private caches and must not override origin restrictions. The design also records that Flutter's application-cache directory is for recreatable cache files and may be cleared by the OS. No persistence dependency or runtime cache was introduced; storage selection remains behind dependency governance and actual public-handler header verification.

References: https://www.rfc-editor.org/rfc/rfc9111.html and https://pub.dev/documentation/path_provider/latest/path_provider/getApplicationCacheDirectory.html


## 2026-12-30 public API cache-header verification

Inspected the feature-branch public list handler (`api/v1/listings.ts`), detail handler (`api/v1/listings/[slug].ts`), and shared response helper (`api/_lib/moderation.ts`). Both list and detail handlers route successful and error JSON responses through the shared `json()` helper. The helper sets `Cache-Control: no-store` on every response and emits neither ETag nor Last-Modified. The method-not-allowed helper also delegates to `json()`.

This means the current public API source explicitly prohibits persistence of list/detail response bodies and validators. The proposed offline-cache freshness/stale defaults are not active permissions. No client-side cache exception is allowed. Any future change requires a separately reviewed route-specific public cache policy, response-header regression tests, and explicit privacy/security review; moderation, authentication, submission and error responses must remain non-cacheable. Source inspection does not establish deployed response headers, and no deployment was accessed or changed.

The offline cache implementation is therefore blocked by two independent gates: (1) the current API `no-store` response contract, and (2) unresolved dependency-license/NOTICE review. Keep Issue #24 open and do not add a storage dependency or persistent cache until both gates are dispositioned. This is a documentation/roadmap checkpoint only; no runtime behavior, database, production settings or deployment changed.


## 2026-12-31 public API no-store regression coverage

Rechecked PR #23, Issue #24, the feature branch and exact-head workflows. The branch head before this change was `2d85c8731ecd9b948f2ffe5d7508fe7f00c8fff6`; PR #23 remains open and Draft, Issue #24 remains open. Web PR #491 and push #490 succeeded. Flutter PR #174 and push #173 failed only at the hosted Pub license audit step; strict lockfile resolution, dependency graph export, Python audit tests, Flutter analyze/tests, SDK notice inventory and evidence upload passed. The separate lockfile-refresh jobs succeeded.

The API response helper in `api/_lib/moderation.ts` remains the single JSON response path and sets `Cache-Control: no-store` plus `X-Content-Type-Options: nosniff`. Added a regression test to `tests/moderation-auth.test.mjs` covering successful JSON, a 503 JSON error, and the 405 method-not-allowed response, including the Allow header. This is test-only: no response policy or runtime behavior changed. The new exact-head CI is required before the regression is considered verified.

The persistent Flutter cache remains blocked by the origin's `no-store` policy and the unresolved 31-package license/NOTICE review. Keep Issue #24 open and the audit fail-closed. No dependency changes, database operations, deployment, production settings changes or merge occurred; PostgreSQL FORGE-TS remains untouched.


## 2027-01-01 exact-head verification checkpoint

Reviewed PR #23, Issue #24, the feature branch, the latest PR workflow jobs and the uploaded Flutter dependency artifact. Feature branch head at inspection: `af005c2570eb815834a412b8921f4e33f9c3b834`.

- Web PR CI #494 (run `52925132109`) succeeded, including unit tests, build and Playwright E2E.
- Flutter PR CI #176 (run `52925132127`) failed only at the hosted Pub license/OSV audit gate. Strict lockfile resolution, graph export, Python audit tests, Flutter analyze/tests, SDK notice inventory and evidence upload succeeded. The lockfile-refresh job also succeeded.
- The exact uploaded report contains 31 hosted packages, 31 readable archive license candidates, 0 publisher-declared license expressions, 16 exact text fingerprints (6 shared groups), 0 returned OSV advisory IDs and no outstanding OSV pagination. The SDK report has all four required roots and six readable files totaling 1,342,504 bytes. This is not a legal-compliance or vulnerability-free attestation.
- Persistent Flutter caching remains blocked by the source API's `Cache-Control: no-store` behavior. No client-side exception is allowed.
- PR #23 remains open/Draft/unmerged; Issue #24 remains open.
- No dependency changes, Supabase access, SQL/migrations/RLS, production deployment/settings changes, or personal-data discovery. PostgreSQL FORGE-TS and ambiguous databases remain untouched.

Next priority: complete maintainer/legal review of the exact package license and NOTICE evidence, with explicit package-level disposition. Keep the automated unknown-license gate fail-closed. Only after that governance gate is resolved should the cache roadmap be reconsidered through a separately reviewed public API response policy.
