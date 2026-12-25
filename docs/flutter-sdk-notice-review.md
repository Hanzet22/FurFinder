# Flutter and Dart SDK notice evidence

Review date: 2026-12-25  
Purpose: collect reproducible raw notice evidence from the exact Flutter toolchain used by CI.

## Scope

`scripts/inventory_flutter_sdk_notices.py` reads only top-level files whose names begin with LICENSE, LICENCE, NOTICE, COPYING, PATENTS or AUTHORS from:

- the Flutter SDK root;
- the bundled Dart SDK at `bin/cache/dart-sdk`;
- `packages/flutter`;
- `packages/flutter_test`;
- `packages/flutter_localizations`;
- the bundled engine package at `bin/cache/pkg/sky_engine`.

The inventory records relative evidence path, byte count, SHA-256 and UTF-8 text. It requires a readable top-level license file in all six roots. It does not follow symlinks, recurse into SDK subdirectories, install software, contact a network service, or infer SPDX identifiers.

## Safety bounds

- 1 MiB maximum per candidate file.
- 4 MiB total readable content across both SDK roots.
- Only regular, non-symlink files are read.
- Missing SDK roots, oversized files, unreadable files and non-UTF-8 candidates are explicit report statuses.
- The CI artifact is evidence for the exact toolchain installed in that run; it is not a permanent statement about later Flutter/Dart releases.

## Reproducible command

From the mobile working directory in CI:

```sh
flutter_root="$(dirname "$(dirname "$(readlink -f "$(command -v flutter)")")")"
python3 ../scripts/inventory_flutter_sdk_notices.py \
  --flutter-root "$flutter_root" \
  --output sdk-notice-report.json
```

The JSON report is uploaded with the dependency evidence artifact.

## Review limitations

A readable SDK LICENSE or NOTICE file is not, by itself, a complete inventory of every third-party component bundled by Flutter, Dart, Android tooling, platform build tools or the final application. Maintainers must compare the report against the exact distribution and toolchain documentation, determine which notices must accompany the app, and obtain the appropriate license review. This script never declares legal compliance or changes the existing fail-closed Pub license gate.

## Current status

The inventory implementation and tests are added to CI. The generated report and exact-head CI results remain pending until the workflow completes. No SDK license has been classified or approved by automation.


## Official source references

- [Flutter FAQ — framework, engine and package licenses](https://docs.flutter.dev/resources/faq)
- [Flutter LicenseRegistry implementation](https://github.com/flutter/flutter/blob/master/packages/flutter/lib/src/foundation/licenses.dart) — documents collection of root LICENSE files into the app's NOTICES asset.
- [Flutter engine sky_engine LICENSE](https://github.com/flutter/flutter/blob/master/engine/src/flutter/sky/packages/sky_engine/LICENSE)
- [Bundled sky_engine cache location](https://github.com/flutter/flutter/issues/18079) — historical Flutter issue documenting download into `bin/cache/pkg/sky_engine/LICENSE`; the exact installed SDK artifact remains the CI evidence source.
- [Dart SDK LICENSE](https://dart.googlesource.com/sdk/+/refs/heads/main/LICENSE)

These sources explain expected license collection paths and presentation mechanisms. They do not establish that every transitive component or final Android app bundle notice has been captured.
