# FurFinder Flutter companion

This is the first read-only Flutter companion foundation. It consumes the same published-only API contract as the web client and does not connect directly to Supabase.

## Configure and run

Set the HTTPS origin that serves the FurFinder public API:

    cd mobile
    flutter pub get
    flutter analyze
    flutter test
    flutter run --dart-define=FURFINDER_API_BASE_URL=https://your-approved-furfinder-origin

The origin above is a configuration example, not a claimed live deployment. No production or preview URL is assumed by the source tree.

## Dependency reproducibility

This directory is a runnable application, so its resolved `pubspec.lock` must be reviewed and committed before CI can enforce immutable dependency resolution. The current workflow resolves dependencies and publishes `pubspec.lock` plus `flutter pub deps --json` as a short-lived GitHub Actions artifact to support review. This artifact is evidence for preparing the lockfile; it is not a substitute for committing the reviewed lockfile. Once the lockfile is committed and reviewed, change CI to `flutter pub get --enforce-lockfile`.

Do not run `flutter pub upgrade` as an incidental CI step. Dependency upgrades require a separate reviewed change with a lockfile diff and compatibility checks.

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

Cursor-driven load-more UI and local listing detail navigation are implemented in the current development slice. Offline caching, localization, accessibility review, report/correction flow, deep links and store packaging remain future work. Pagination uses the server-issued opaque cursor unchanged, stops when no next cursor is supplied, deduplicates overlapping listing IDs, and offers a retry action without discarding the already loaded page. This package is a development foundation, not a release candidate.
