# Flutter dependency audit pipeline

## Scope

The locked Flutter graph exported by `flutter pub deps --json` is the sole dependency inventory input. The reviewed graph for PR #23 head `6248db5639fff5f55189e28e7497a18275348fc5` contains 36 nodes: 32 hosted Pub packages and 4 Flutter SDK packages.

`scripts/audit_flutter_dependencies.py` inventories each hosted package at its exact resolved version. It reads version-specific pub.dev metadata, verifies the downloaded archive against pub.dev's `archive_sha256`, then inspects license/notice candidate files from that archive without extracting paths to disk. It records each readable file's archive path, byte count, SHA-256 and UTF-8 text. It also submits exact name/version pairs to OSV's batch API using ecosystem `Pub`.

## Archive inspection safeguards

- Only HTTPS archive URLs supplied by the exact-version pub.dev metadata response are accepted.
- The downloaded compressed archive is capped at 100 MiB and must match the registry SHA-256 before parsing.
- Archive inspection is in-memory; no member path is written to the runner filesystem.
- At most 10,000 archive members are inspected.
- Candidate license/notice files are limited to recognized `LICENSE*`, `COPYING*` and `NOTICE*` basenames.
- Each candidate is capped at 256 KiB and the total readable candidate content is capped at 1 MiB per package.
- Non-regular members are ignored. Oversized, unreadable, non-UTF-8 and over-budget candidates are explicitly marked.
- Extracted text is evidence only. The tool does not infer an SPDX expression, legal status or compatibility from the file contents.

## Report and CI behavior

The report is written to `mobile/dependency-audit-report.json` and uploaded with the Flutter dependency evidence artifact. It includes publisher-declared metadata, archive integrity evidence, extracted license/notice candidates, OSV identifiers and retrieval time. No lockfile, package version, application source, or database is modified.

The Flutter workflow runs the audit after dependency resolution, Python audit unit tests, Flutter analysis and Flutter tests. The report is uploaded even when the external audit fails.

The audit exits unsuccessfully when:
- a pub.dev metadata request fails or returns a different version;
- an archive URL is not HTTPS, archive SHA-256 metadata is absent, or the downloaded archive hash differs;
- archive parsing or bounded license evidence collection fails;
- the OSV batch response is missing, malformed or does not align with the graph;
- OSV reports a pagination token (the result is incomplete);
- any hosted package has no publisher-declared license expression; or
- OSV returns one or more advisory IDs.

An advisory is a review finding, not an automatic instruction to upgrade or suppress a package.

## Exact license-text fingerprint groups

The generated report also groups readable UTF-8 LICENSE/NOTICE candidates by their exact SHA-256 content hash. Each group lists the package/version/path references sharing that byte-identical text and its byte count. This reduces duplicate manual reading while preserving package-level provenance.

Fingerprint grouping is not license identification: it does not assign SPDX identifiers, prove publisher intent, establish legal compatibility, or remove the unknown-license gate. Non-UTF-8 and unreadable candidates are excluded from groups and remain separately represented in each package record.

## Evidence interpretation and limitations

- pub.dev's `pubspec.license` is publisher-provided metadata, not independent legal advice or proof that the archive contains the expected license text.
- A readable LICENSE/NOTICE file does not automatically resolve an unknown license expression. A person must review the text and record the legal identification with provenance.
- SPDX expressions must be checked for compatibility with FurFinder's distribution model, and required license/NOTICE texts must be collected from upstream packages.
- Missing metadata and missing/unreadable archive files remain unresolved; no license is inferred.
- OSV queries use exact locked versions and the documented Pub ecosystem. An empty OSV result means no matching indexed advisory was returned at retrieval time, not that a package is vulnerability-free.
- OSV pagination tokens require per-query follow-up requests; the current audit fails closed rather than silently accepting partial results.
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

The network audit contacts only the public pub.dev version/archives and OSV batch APIs. It does not enumerate community members, collect personal data, or access Supabase.

## Current status

The audit now collects bounded, SHA-256-verified upstream license/notice text from exact locked package archives. The extracted text remains subject to manual review; the tool deliberately does not auto-classify license terms. Exact-head GitHub Actions must pass the new unit tests and regenerate the evidence report before any claim about actual package-license coverage or advisory results is made.

Issue #24 remains open until the generated report is reviewed, unknown licenses/advisories are resolved or explicitly dispositioned, upstream license notices are checked, and exact-head Flutter verification passes.


## Flutter and Dart SDK notice inventory

CI also runs `scripts/inventory_flutter_sdk_notices.py` against the exact installed Flutter SDK root and its bundled `bin/cache/dart-sdk` directory. It records top-level LICENSE/LICENCE/NOTICE/COPYING/PATENTS/AUTHORS candidates, their relative paths, byte counts, SHA-256 values and UTF-8 text. The inventory does not recurse, follow symlinks, identify SPDX licenses or make compatibility decisions.

The report is `mobile/sdk-notice-report.json` and is uploaded with the dependency evidence artifact. It requires a readable top-level license file in both SDK roots. The scan is bounded to 1 MiB per file and 4 MiB total. Platform toolchains, nested components and final application-bundle notices remain outside this inventory.

See [Flutter and Dart SDK notice evidence review](flutter-sdk-notice-review.md). A successful inventory is evidence collection only; the Pub unknown-license gate remains unchanged.


The SDK notice inventory covers the Flutter SDK root, bundled Dart SDK root, Flutter framework package, flutter_test package, flutter_localizations package, and bundled sky_engine package. Flutter's LicenseRegistry implementation documents that root LICENSE files from packages are collected into the application's NOTICES asset. See [the SDK notice review](flutter-sdk-notice-review.md). The inventory is raw evidence only and does not establish complete third-party notice coverage or legal compliance.

## OSV batch pagination

The OSV querybatch endpoint paginates each package query independently. The audit now follows only the queries that return next_page_token, passing each token back as that query's page_token. Results are accumulated against their original package index, advisory IDs are deduplicated per package, and the audit fails closed on malformed or misaligned follow-up responses, repeated tokens, or more than 100 follow-up pages.

This behavior follows the official OSV querybatch pagination contract: https://google.github.io/osv.dev/post-v1-querybatch/. A successful first response is not treated as complete while any query has a continuation token. Empty advisory results are still described only as no matching indexed advisory returned for the queried version at retrieval time.
