# Pub.dev license metadata contract correction

Review date: 2027-01-02  
Repository head reviewed: `f676c51d4a48a6e58218339f4fc26f93ec4842eb`  
Flutter PR workflow: #179, run `53109424254`  
Artifact: `flutter-dependency-evidence-53109424254` (artifact ID `18389339049`)  
Artifact SHA-256: `4121b28cff279ed17afa6881388046176705876b1860c6b2227ee9dbc5993029`  
Report generated: `2027-01-01T07:53:58+00:00`

## Important correction

The current dependency audit reads `pubspec.license` as though it were publisher-declared license metadata. The current official Dart pubspec reference does **not** list `license` among supported fields and explicitly says that Pub ignores all other fields. Therefore, absence of `pubspec.license` must not be described as 31 publishers failing to provide a supported declaration. It is an unsupported metadata assumption in this audit.

This does not establish the license of any dependency, and it does not remove the need to review the actual archive contents. It corrects the meaning of the existing gate: the audit has not established a version-specific license classification through a supported pubspec field.

Official references:
- Dart pubspec supported fields: https://dart.dev/tools/pub/pubspec
- Pub.dev supported API contract: https://pub.dev/help/api
- Pana, the package analysis tool used by pub.dev: https://github.com/dart-lang/pana
- Pub.dev issue discussing a proposed pubspec license field (closed): https://github.com/dart-lang/pub-dev/issues/5535
- Pub.dev issue requesting a version API license field (open at retrieval): https://github.com/dart-lang/pub-dev/issues/7475

## Exact artifact findings

The downloaded artifact was inspected on 2027-01-02. Its report records:

| Measure | Result |
|---|---:|
| Hosted packages in the resolved graph | 31 |
| Readable archive LICENSE/NOTICE candidates | 31 |
| Packages without readable candidates | 0 |
| Values found in the raw `pubspec.license` property | 0 |
| Unique readable UTF-8 text fingerprints | 16 |
| Fingerprint groups shared by multiple packages | 6 |
| OSV advisory IDs returned | 0 |
| Outstanding OSV pagination tokens | 0 |

All 31 package archives were verified against the exact-version SHA-256 supplied by pub.dev before their candidate files were read. The SDK notice inventory remains a separate evidence stream.

The empty OSV result means no matching indexed advisory was returned for the queried package versions at retrieval time. It is not proof that the packages are vulnerability-free.

## Correct interpretation

- The archive LICENSE/NOTICE text is primary evidence to preserve and review.
- Exact SHA-256 groups are a deduplication aid only; they do not identify a license or prove legal equivalence.
- A raw `license` key in a pubspec payload, if encountered, is not a supported Pub declaration under the current pubspec reference. Preserve it as untrusted raw metadata, not as an authoritative approval.
- A missing `pubspec.license` key is not itself a publisher non-compliance finding.
- No package license, SPDX expression, copyright attribution, Apache NOTICE obligation, or distribution compatibility conclusion is approved by this correction.

## Required audit redesign

Replace the current missing-`pubspec.license` gate with a version-pinned, maintainer-reviewed disposition manifest. Each package entry should bind at minimum:

- package name and exact locked version;
- exact pub.dev archive SHA-256;
- each reviewed LICENSE/NOTICE candidate path and SHA-256;
- reviewed SPDX expression (or explicit unresolved/NOASSERTION state);
- evidence references and review date;
- reviewer role/identity appropriate to the project's governance;
- copyright/NOTICE review result;
- distribution-compatibility disposition.

CI should validate manifest completeness and exact hash/version binding, but must never infer or approve an SPDX expression from text fingerprints. Missing, stale, mismatched, unresolved, or unreviewed entries must continue to fail closed. No blanket approval should carry forward to a different package version or archive hash.

Until that validator and the required human dispositions exist, the audit remains a release blocker. Issue #24 stays open.

## Exact-head workflow result

For PR run #179 on the reviewed head:
- strict lockfile resolution: passed;
- dependency graph export: passed;
- audit unit tests: passed;
- Flutter analyze: passed;
- Flutter tests: passed;
- hosted license/OSV audit: failed closed;
- Flutter/Dart SDK notice inventory: passed;
- evidence artifact upload: passed;
- lockfile refresh evidence job: passed.

The Web PR workflow #497 passed. The Flutter audit failure remains expected under the current audit rule, but its "missing publisher declaration" interpretation is corrected by this note.

## Boundaries

No dependency version, lockfile, application runtime, API cache policy, database, or production setting was changed by this review. No Supabase project was accessed. PostgreSQL FORGE-TS and every ambiguous database remain untouched. No community-member or individual furry data was collected. No deployment or merge occurred.
