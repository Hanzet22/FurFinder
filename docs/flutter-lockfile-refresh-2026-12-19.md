# Flutter lockfile refresh evidence — 2026-12-19

## Source and provenance

Candidate lockfile downloaded from GitHub Actions diagnostic artifact `flutter-lockfile-refresh-50249848274`, artifact ID `17205299371`, produced by Flutter companion CI run `50249848274` on branch `feat/furfinder-rounds-200-250-platform`, head `274e62e4a44a5255c00fc12d3a075791e5568b73`.

The diagnostic job completed successfully with Flutter stable and ran:
- independent pub.dev registry/archive/committed-lockfile SHA-256 checks for `http_parser 4.1.2`, `lints 5.1.1`, and `test_api 0.7.14`;
- `dart pub cache repair`;
- ordinary `flutter pub get`;
- `flutter pub deps --json`;
- artifact upload.

## Review result

The candidate `pubspec.lock` differs from the committed lockfile by exactly one scalar value: the `test_api 0.7.14` hosted archive SHA-256. The candidate value is `0a10344e901e5b2e63819567951cb6a06673ed6b84f40462188ff5a0c41f371f`, matching both the pub.dev registry metadata and the independently downloaded archive recorded by the diagnostic.

The `http_parser 4.1.2` and `lints 5.1.1` entries, versions, and hashes are unchanged. No package version changed and no dependency upgrade was performed.

The complete SDK-generated candidate lockfile was committed as a whole; no hash was manually edited.

## Commit and verification

Commit: `dc90257f9a95500f6512fc354ba2f4d9016915e5`.

GitHub compare against the prior head shows exactly one changed file (`mobile/pubspec.lock`) and one changed line (the test_api hash).

New push workflows were queued for this commit:
- Flutter companion CI: run `50458874181`
- Web CI: run `50458874149`

These runs were queued when this note was written. Strict dependency resolution, Flutter analyze, Flutter tests, and Web CI outcomes on the new exact head are not yet verified. Keep issue #24 open until strict resolution, analyze, and tests pass on the same exact commit.

## Boundaries

No Supabase database operation, deployment, production setting change, PR merge, dependency version upgrade, or personal-data discovery was performed.
