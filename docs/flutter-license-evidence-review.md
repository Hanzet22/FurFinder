# Flutter hosted dependency license evidence review

Review date: 2026-12-24  
Source run: Flutter companion CI #107, run `51273971404`  
Source commit: `cd8521d8cc668a0bed2bffb1a8cf5cbd2c87e3c0`  
Artifact: `flutter-dependency-evidence-51273971404` (artifact ID `17637941245`)  
Report generation time: `2026-12-23T07:16:36Z`

## Result

The downloaded report contains **31 hosted Pub packages** and **4 Flutter SDK packages**. All 31 hosted archives passed their pub.dev SHA-256 check, and each contained one readable `LICENSE` file. No package had publisher-declared license metadata in this run. OSV returned no advisory IDs and no pagination tokens for these exact package versions.

The archive texts have been compared by their operative clauses and headings against the SPDX reference texts. The resulting identifiers below are **provisional text-identification candidates**, not publisher declarations, legal opinions, a compatibility decision, or permission to remove the fail-closed audit gate.

- 28 package archive texts match the BSD 3-Clause form, SPDX candidate `BSD-3-Clause`.
- 3 package archive texts contain the Apache License Version 2.0 text, SPDX candidate `Apache-2.0`.
- No archive text was missing or unreadable in this artifact.
- Four SDK packages (`flutter_test`, `flutter`, `sky_engine`, `flutter_localizations`) are outside the hosted archive inventory and still require a separate Flutter/Dart SDK notice review.

## Package-level evidence

Each SHA-256 below is the hash of the exact UTF-8 `LICENSE` file extracted in memory from the independently downloaded, registry-hash-verified package archive.

| Package | Locked version | Provisional text match | LICENSE SHA-256 |
|---|---:|---|---|
| `async` | `2.13.1` | `BSD-3-Clause` | `ff15faa32a2e638107b7789592b14426162a75ba620044ee2340a20ec6ce5e73` |
| `boolean_selector` | `2.1.2` | `BSD-3-Clause` | `b71519245009a3b8f126196a5408ec031e216e8e0d985085958c6543f82a8a2a` |
| `characters` | `1.4.1` | `BSD-3-Clause` | `0371d1da6a57fb791db29d29b95333429205f51f3cb2eb3a0c12d91838a38744` |
| `clock` | `1.1.3` | `Apache-2.0` | `58d1e17ffe5109a7ae296caafcadfdbe6a7d176f0bc4ab01e12a689b0499d8bd` |
| `collection` | `1.19.1` | `BSD-3-Clause` | `ff15faa32a2e638107b7789592b14426162a75ba620044ee2340a20ec6ce5e73` |
| `cupertino_ui` | `1.1.8` | `BSD-3-Clause` | `420f7739f169097f0aad1242045169cd643c8f1d94e62866fad265ae4c369b7d` |
| `fake_async` | `1.3.3` | `Apache-2.0` | `58d1e17ffe5109a7ae296caafcadfdbe6a7d176f0bc4ab01e12a689b0499d8bd` |
| `flutter_lints` | `5.0.0` | `BSD-3-Clause` | `89519eca6f7b9529b35bdddd623a58c3af06a88c458dbd6531ddb4675acf75a9` |
| `http` | `1.6.0` | `BSD-3-Clause` | `3c32b53167c7dae9190c38dab5dd9fe1789c53623ebc7d1babcb29914c5b3f16` |
| `http_parser` | `4.1.2` | `BSD-3-Clause` | `3c32b53167c7dae9190c38dab5dd9fe1789c53623ebc7d1babcb29914c5b3f16` |
| `intl` | `0.20.3` | `BSD-3-Clause` | `7e124af6a556f045cb3a20cafbdaa31602ac2c82cbcb3c3b15faaaf514b06028` |
| `leak_tracker` | `11.0.2` | `BSD-3-Clause` | `08a004aa8956c3cf3b24f7f69c966247233953e18e6afaa61191ea47b7eb70f6` |
| `leak_tracker_flutter_testing` | `3.0.10` | `BSD-3-Clause` | `08a004aa8956c3cf3b24f7f69c966247233953e18e6afaa61191ea47b7eb70f6` |
| `leak_tracker_testing` | `3.0.2` | `BSD-3-Clause` | `08a004aa8956c3cf3b24f7f69c966247233953e18e6afaa61191ea47b7eb70f6` |
| `lints` | `5.1.1` | `BSD-3-Clause` | `421fe78c3b5df297f8b4ab2c74f2450a274ee6d245a113091f6b9f90570af193` |
| `listen` | `1.0.1` | `BSD-3-Clause` | `420f7739f169097f0aad1242045169cd643c8f1d94e62866fad265ae4c369b7d` |
| `matcher` | `0.12.20` | `BSD-3-Clause` | `3c32b53167c7dae9190c38dab5dd9fe1789c53623ebc7d1babcb29914c5b3f16` |
| `material_color_utilities` | `0.13.0` | `Apache-2.0` | `d103f246ef4c18dab8af0c1dcf6a8af884e5cff554da7261a48ac43c17d98f2e` |
| `material_ui` | `1.13.0` | `BSD-3-Clause` | `420f7739f169097f0aad1242045169cd643c8f1d94e62866fad265ae4c369b7d` |
| `meta` | `1.19.0` | `BSD-3-Clause` | `b71519245009a3b8f126196a5408ec031e216e8e0d985085958c6543f82a8a2a` |
| `path` | `1.9.1` | `BSD-3-Clause` | `3c32b53167c7dae9190c38dab5dd9fe1789c53623ebc7d1babcb29914c5b3f16` |
| `source_span` | `1.10.2` | `BSD-3-Clause` | `3c32b53167c7dae9190c38dab5dd9fe1789c53623ebc7d1babcb29914c5b3f16` |
| `stack_trace` | `1.12.2` | `BSD-3-Clause` | `ff0b91d4f3c32b25cb6ec84985e8da89b0ba2a2b2f7eef353cda5e5423a20390` |
| `stream_channel` | `2.1.4` | `BSD-3-Clause` | `ff15faa32a2e638107b7789592b14426162a75ba620044ee2340a20ec6ce5e73` |
| `string_scanner` | `1.4.1` | `BSD-3-Clause` | `3c32b53167c7dae9190c38dab5dd9fe1789c53623ebc7d1babcb29914c5b3f16` |
| `term_glyph` | `1.2.2` | `BSD-3-Clause` | `ea97a7558a7bd7cee4e2355f7529e3cbebb0dcbb546ddb9a90f10c9eb6b08da5` |
| `test_api` | `0.7.14` | `BSD-3-Clause` | `ff1b9f0df9036c04be424b1e3ce12789bea880ad5ffc3a48e069ae2d40a087a4` |
| `typed_data` | `1.4.0` | `BSD-3-Clause` | `ff15faa32a2e638107b7789592b14426162a75ba620044ee2340a20ec6ce5e73` |
| `vector_math` | `2.4.4` | `BSD-3-Clause` | `420f7739f169097f0aad1242045169cd643c8f1d94e62866fad265ae4c369b7d` |
| `vm_service` | `15.4.0` | `BSD-3-Clause` | `ad6a71997da90924b2cfb1fb47ec46537f70faf469efe016168794ae45ed6888` |
| `web` | `1.1.2` | `BSD-3-Clause` | `aa913ff50d7542eb8cc35b9f48a80928ac6819ba9057f85d424655e3e8dc271c` |

## Matching basis

- BSD candidate: the archive text contains the three operative redistribution conditions, the non-endorsement clause and the warranty/liability disclaimer described by SPDX's BSD-3-Clause matching guidance. Copyright-holder names and years vary as expected for this form.
- Apache candidate: the archive text begins with the Apache License, Version 2.0, January 2004 heading and contains its numbered terms. It was compared against the Apache Software Foundation's canonical text.

References:
- SPDX BSD-3-Clause: https://spdx.org/licenses/BSD-3-Clause
- SPDX license-list purpose and matching guidance: https://spdx.org/licenses/
- Apache License 2.0 canonical text and identifier: https://www.apache.org/licenses/LICENSE-2.0.txt

## Outstanding acceptance gates

1. A maintainer/legal reviewer must confirm the provisional package-to-SPDX mapping and distribution obligations.
2. Confirm package-level copyright notices and whether any additional NOTICE files or bundled third-party components exist beyond the candidate scan.
3. Review required Apache-2.0 NOTICE/attribution obligations and ensure required texts are included in the distributed notices.
4. Review Flutter/Dart SDK notices separately for the four SDK graph nodes.
5. Review package provenance, maintenance status and the exact-version OSV results; zero returned advisory IDs is not a vulnerability-free guarantee.
6. Only after the above review should the maintainer decide whether to revise the audit's unknown-license gate or add a separately reviewed license-disposition manifest.

Until those gates are accepted, Issue #24 remains open and the automated audit remains fail-closed. No dependency version, lockfile, runtime code, database or production setting is changed by this evidence document.


## Additional matching and NOTICE review notes (2026-12-24)

A second source check against SPDX's license-matching documentation confirms that BSD-3-Clause permits specified replaceable variations in clause 3, including wording naming an organization rather than the generic copyright holder. This supports the *candidate* match for the Dart/Flutter BSD-style texts, but a formal match should still be validated against the SPDX XML template and matching guidelines rather than inferred from a broad keyword search.

The Apache-2.0 candidates were compared with the Apache Software Foundation's canonical Version 2.0 text. Section 4 requires a copy of the license, retention of relevant notices, and—only where the upstream work includes a NOTICE file—propagation of the applicable attribution notices into a readable NOTICE, source/documentation location, or customary generated display. The current package archives exposed LICENSE candidates only; this does not eliminate the need to inspect the corresponding upstream repositories and final distribution contents for package-specific NOTICE material.

Authoritative references:
- SPDX BSD-3-Clause matching notes: https://spdx.org/licenses/BSD-3-Clause
- SPDX license matching guidance: https://github.com/spdx/license-list-XML/blob/main/DOCS/license-match.md
- Apache License 2.0, section 4: https://www.apache.org/licenses/LICENSE-2.0.txt
- Apache Software Foundation application guidance: https://apache.org/legal/apply-license

The Apache Software Foundation's own project-distribution policies are not automatically assumed to govern every third-party Pub package. The package's actual license and included notices remain the controlling evidence to review.


## Exact-content fingerprint follow-up (2026-12-27)

The Flutter audit now emits `license_text_groups`, grouping readable UTF-8 license candidates by exact SHA-256. Groups retain every package name, locked version and archive path. This is a deduplication aid for maintainer review only; it does not identify SPDX licenses, establish compatibility, or clear the publisher-metadata gate. Package-level hashes and archive provenance remain authoritative.


## Exact-head evidence refresh — 2026-12-31

Source: Flutter companion PR workflow run #176 (`52925132127`) for PR #23, using the PR merge checkout whose merge commit was `67e10be972fc5a75d0696aea6991974715a723ab` and whose feature-branch head was `af005c2570eb815834a412b8921f4e33f9c3b834`. The uploaded artifact is `flutter-dependency-evidence-52925132127` (artifact ID `18313002593`, SHA-256 `4e430cd82768e47a8cb70e30866c3fe2602eb5221344b99e9199f5a38ea1b37a`).

The refreshed `dependency-audit-report.json` was inspected directly:

| Measure | Result |
|---|---:|
| Hosted packages | 31 |
| Publisher-declared license expressions | 0 |
| Unknown publisher license expressions | 31 |
| Readable archive LICENSE/NOTICE candidates | 31 |
| Packages without readable candidate files | 0 |
| Exact readable-text SHA-256 groups | 16 |
| Groups shared by multiple packages | 6 |
| OSV advisory IDs returned | 0 |
| Packages with remaining OSV pagination | 0 |

The SDK notice report from the same artifact records six readable files totaling 1,342,504 bytes. All four required roots (`flutter_sdk`, `dart_sdk`, `flutter_package`, `sky_engine_package`) are present. Optional `flutter_test` and `flutter_localizations` package roots have no top-level license candidate. The inventory is bounded raw evidence, not complete bundle notice coverage or legal approval.

Exact-head PR workflow outcomes for this evidence refresh:
- Web CI #494: success, including npm tests, production build and Playwright E2E.
- Flutter CI #176: failed only at “Audit hosted package licenses and OSV advisories”. Strict lockfile resolution, dependency graph export, Python audit tests, Flutter analyze, Flutter tests, SDK notice inventory, and evidence upload all succeeded.
- Flutter lockfile-refresh job: success.

The audit failure is expected under the current fail-closed rule because all 31 publisher license expressions remain absent. The readable archive texts and exact fingerprints are evidence for a human reviewer; they do not by themselves establish publisher intent, SPDX identity, compatibility, or notice sufficiency. No license was inferred or approved in this update. Issue #24 remains open.

This refresh supersedes the older run metadata above for current CI evidence; it does not change package versions, lockfile contents, audit behavior, application runtime, database state, or deployment state.
