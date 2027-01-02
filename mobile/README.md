# FurFinder Flutter companion

This is the first read-only Flutter companion foundation. It consumes the same published-only API contract as the web client and does not connect directly to Supabase.

## Configure and run

Set the HTTPS origin that serves the FurFinder public API:

    cd mobile
    flutter pub get --enforce-lockfile
    flutter analyze
    flutter test
    flutter run --dart-define=FURFINDER_API_BASE_URL=https://your-approved-furfinder-origin

The origin above is a configuration example, not a claimed live deployment. No production or preview URL is assumed by the source tree.

## Dependency reproducibility

This is a runnable application and commits the SDK-generated `pubspec.lock`. CI enforces the committed resolution with `flutter pub get --enforce-lockfile`, then exports `flutter pub deps --json` as short-lived review evidence.

Do not run `flutter pub upgrade` as an incidental CI step. Dependency upgrades require a separate reviewed change with a lockfile diff, compatibility checks, license/notice review, and advisory review. See [the dependency review](../docs/flutter-dependency-review.md) for the resolved graph and [the automated audit design](../docs/flutter-dependency-audit.md) for Pub license metadata and OSV evidence, including its limitations.

## Architecture

- lib/data/directory_api_client.dart: stateless HTTPS GET client for the public list and detail routes.
- lib/data/directory_repository.dart: repository boundary for published directory data.
- lib/models/directory_listing.dart: immutable allowlisted public models and cursor-page envelope.
- lib/main.dart: minimal Explore shell with loading, empty, error and retry states.

## Security boundaries

- Read-only public API only; no direct Supabase connection.
- No API key, service-role key, moderator route, submission route or account credential.
- No attendee/member search, private rosters, direct messaging, precise location, personal-data scraping or public minor profiles.
- Rejects non-HTTPS API origins and sends only GET requests with an Accept header.
- Models retain only the public fields in openapi/furfinder-public-v1.json.

## Not implemented

Offline caching, localization, manual accessibility review, report/correction flow, deep links and store packaging remain future work. Pagination uses the server-issued opaque cursor unchanged, stops when no next cursor is supplied, deduplicates overlapping listing IDs, and offers a retry action without discarding the already loaded page. This package is a development foundation, not a release candidate.
