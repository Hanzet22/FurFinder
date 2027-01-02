# Flutter and Dart SDK notice evidence

Review date: 2026-12-26  
Purpose: collect reproducible raw notice evidence from the exact Flutter toolchain used by CI.

## Scope

`scripts/inventory_flutter_sdk_notices.py` reads only top-level files whose names begin with LICENSE, LICENCE, NOTICE, COPYING, PATENTS or AUTHORS from:

- the Flutter SDK root (required);
- the bundled Dart SDK at `bin/cache/dart-sdk` (required);
- `packages/flutter` (required framework package evidence);
- `bin/cache/pkg/sky_engine` (required engine dependency evidence);
- `packages/flutter_test` (optional package-root evidence);
- `packages/flutter_localizations` (optional package-root evidence).

The Flutter FAQ identifies the framework as BSD-3-Clause and points to the `sky_engine/LICENSE` file for engine dependencies. The SDK package roots for `flutter_test` and `flutter_localizations` are recorded, but a missing package-root license candidate is reported as `no_license_candidate`, not silently interpreted as a license or treated as a missing required SDK license. The Flutter tool's LicenseRegistry documentation describes collection of root LICENSE files from packages that provide them into the application's NOTICES asset.

The inventory records relative evidence path, byte count, SHA-256 and UTF-8 text. It does not follow symlinks, recurse into SDK subdirectories, install software, contact a network service, or infer SPDX identifiers.

## Safety bounds

- 2 MiB maximum per candidate file.
- 4 MiB total readable content across all six roots.
- Only regular, non-symlink files are read.
- Missing required SDK roots, oversized files, unreadable files and non-UTF-8 candidates are explicit report statuses.
- Optional package roots with no LICENSE/LICENCE/COPYING candidate are reported separately and do not fail the required-root gate.
- The `sky_engine/LICENSE` file is a generated aggregate and is larger than an ordinary package license; the 2 MiB per-file bound accommodates the current observed file while remaining bounded.
- The CI artifact is evidence for the exact toolchain installed in that run; it is not a permanent statement about later Flutter/Dart releases.

## Reproducible command

From the mobile working directory in CI:

```sh
flutter_root="$(dirname "$(dirname "$(readlink -f "$(command -v flutter)")")")"
python3 ../scripts/inventory_flutter_sdk_notices.py \
  --flutter-root "$flutter_root" \
  --output sdk-notice-report.json
```

The JSON report is uploaded with the dependency resolution and audit evidence artifact.

## Review limitations

A readable SDK LICENSE or NOTICE file is not, by itself, a complete inventory of every third-party component bundled by Flutter, Dart, Android tooling, platform build tools or the final application. Maintainers must compare the report against the exact distribution and toolchain documentation, determine which notices must accompany the app, and obtain the appropriate license review. This script never declares legal compliance or changes the existing fail-closed Pub license gate.

## Current status

The inventory implementation and tests are integrated into Flutter CI. The 2026-12-25 exact-head artifact for PR head `332f948b15081769adcc89fe445e1d5b1336e6ec` showed:

- Flutter SDK root LICENSE: readable.
- Bundled Dart SDK root LICENSE: readable.
- Flutter framework package LICENSE: readable.
- `sky_engine/LICENSE`: present but 1,331,982 bytes, exceeding the previous 1 MiB per-file limit.
- `flutter_test` and `flutter_localizations`: no top-level license candidate was found in those package roots.
- The prior implementation incorrectly required a readable license candidate from all six roots, so the SDK inventory step failed despite the three required core sources being present.

The follow-up changes raise the per-file bound to 2 MiB, require only the Flutter SDK, Dart SDK, framework package and sky_engine roots, and report the test/localization package-root status separately. New regression tests cover the observed large engine license and optional package roots. Exact-head CI for this correction is pending; the new artifact must be inspected before claiming the issue is resolved.

No SDK license has been classified or approved by automation.

## Official source references

- [Flutter FAQ — framework, engine and package licenses](https://docs.flutter.dev/resources/faq)
- [Flutter LicenseRegistry implementation](https://github.com/flutter/flutter/blob/master/packages/flutter/lib/src/foundation/licenses.dart) — documents collection of root LICENSE files from packages that provide them into the app's NOTICES asset.
- [Flutter engine sky_engine LICENSE](https://github.com/flutter/flutter/blob/master/engine/src/flutter/sky/packages/sky_engine/LICENSE)
- [Bundled sky_engine cache location](https://github.com/flutter/flutter/issues/18079) — historical Flutter issue documenting download into `bin/cache/pkg/sky_engine/LICENSE`; the exact installed SDK artifact remains the CI evidence source.
- [Dart SDK LICENSE](https://dart.googlesource.com/sdk/+/refs/heads/main/LICENSE)

These sources explain expected license collection paths and presentation mechanisms. They do not establish that every transitive component or final Android app bundle notice has been captured.
