# Flutter offline directory cache policy (design proposal)

Status: design only; no cache implementation or storage dependency is introduced by this document.

## Purpose and scope

Define a privacy-bounded cache for the read-only Flutter companion before selecting a persistence adapter or changing runtime behavior. The cache is for published organization-level directory records and public-facing community, convention, and service listings only. It is not a cache for user accounts, individual furry profiles, attendee records, submissions, moderation data, or private communications.

The current mobile client has an HTTPS-only GET boundary and allowlisted `DirectoryListing` / `DirectoryPage` models. The repository currently delegates directly to `DirectoryApiClient`; it has no cache adapter, freshness metadata, or persistence behavior.

## Eligibility rules

- Cache only a successful HTTP 200 response after the existing model validation succeeds.
- Cache only published organization/community/convention/resource records and public-facing service records intentionally published for directory discovery.
- Do not persist individual-person profiles. The current `artist` category is not cache-eligible until the API can distinguish a public service listing from an individual profile and the required opt-in provenance is available.
- Never cache submissions, moderation routes, draft/unpublished records, auth/session material, private contact details, precise personal location, attendee/member lists, or any record about a minor.
- Never add direct Supabase access to the mobile app.
- A response with `Cache-Control: no-store` or `private` is not persisted. Do not infer cache permission from a missing header.

## Cache identity and payload

Use a versioned envelope with:
- schema version;
- canonical request identity (route plus normalized public filters, page limit, and cursor digest);
- fetched-at timestamp;
- freshness deadline and stale deadline;
- optional ETag / Last-Modified validator, if supplied by the API;
- fully validated allowlisted response payload.

Do not log request URLs containing opaque cursors. Do not use a cursor as a user identifier. Keep the opaque next cursor only inside the cache entry if needed to resume the same public pagination sequence; never expose it in diagnostics or analytics.

List pages are keyed by the complete normalized query and page cursor, so results from different filters or cursor positions cannot be mixed. A detail entry is keyed by the validated public slug. Do not combine pages into a synthetic page unless IDs are deduplicated and the original server cursor/has-more semantics remain intact.

## Freshness and stale behavior (proposed defaults)

These are product defaults for review, not claims about current server headers:
- Fresh lifetime: 24 hours maximum.
- Stale-while-offline window: up to 7 days from the successful fetch.
- Server-provided `max-age` may shorten the 24-hour cap, never extend it.
- `no-cache`, `no-store`, `private`, malformed directives, or absent explicit cache permission disable persistence for that response.
- Conditional revalidation with ETag / Last-Modified is allowed only after the public API explicitly supports validators.
- A network failure or timeout may show a stale entry within the 7-day window, with a visible “Saved data” timestamp and a retry action.
- A successful 404, 401, 403, or other policy/authorization response must not be replaced by stale data. Stale fallback is for transport failure and selected 5xx failures only.
- Never label stale data as current or verified.

The API currently exposes JSON models but the inspected Flutter client does not read response cache headers. Before implementation, confirm the deployed public handlers' cache directives and add an explicit, documented server policy if one is needed. Do not assume a deployment URL.

## Expiry, size limits, and purge

Proposed bounded defaults:
- Maximum serialized cache size: 5 MiB.
- Maximum entries: 500.
- Purge entries past the 7-day stale deadline on app startup and after cache writes.
- Evict least-recently-used entries when either bound is exceeded.
- Purge malformed envelopes, unsupported schema versions, invalid payloads, and entries failing the public-field allowlist.
- Provide an explicit “Clear saved directory data” action in a future UI.
- A schema-version change invalidates old entries; do not attempt lossy migrations of public listing payloads.
- Cache writes are atomic: write a complete temporary envelope, validate it, then replace the prior entry. A failed write leaves the prior valid entry untouched.

## Failure and consistency rules

- Do not cache non-200 responses, malformed JSON, model-validation failures, partial page sequences, or untrusted redirects.
- Do not discard already loaded in-memory pages when a refresh fails.
- A stale list must retain the original page boundary and cursor metadata.
- Deduplicate only by the server listing ID; do not merge records based on names, URLs, or inferred identity.
- A newer successful response replaces the matching query/detail entry.
- If an API response removes a listing or returns 404, remove the corresponding detail cache entry after the successful response; do not resurrect it from stale storage.
- Cache failures must not break online directory browsing; treat storage as best-effort and surface only non-sensitive diagnostics.

## Implementation sequence

1. Confirm server cache headers and whether validators are supported; record the observed handler behavior.
2. Select a persistence adapter only after the dependency license/advisory review is dispositioned. Prefer no new dependency if a supported platform API is already available.
3. Add pure Dart cache-envelope, key-normalization, freshness, and purge policy classes with injected clock/storage interfaces.
4. Add tests for filter isolation, cursor isolation, expiry boundaries, stale fallback eligibility, no-store/private responses, schema invalidation, size/count eviction, atomic replacement, and purge.
5. Integrate the cache behind `DirectoryRepository`; keep the API client HTTPS-only and GET-only.
6. Add UI states that distinguish fresh, stale/offline, empty, and retrying data.
7. Verify on Android devices and test restart/offline behavior. No production deployment is implied.

## Acceptance criteria

- No cache storage for ineligible personal/profile data or non-public routes.
- No persistent write without explicit cache permission from the response.
- Freshness and stale windows are deterministic under an injected clock.
- Stale fallback is limited to eligible network/5xx failures and clearly labeled.
- Purge and storage limits are covered by automated tests.
- Online browsing still works if storage is unavailable.
- Exact-head Flutter analyze/tests pass.
- Manual Android offline/restart verification is recorded separately.

## Explicit non-goals

No Supabase/database operations, SQL, migrations, RLS changes, production writes, telemetry, analytics, tracking, automatic public-source imports, or deployment. PostgreSQL FORGE-TS and any ambiguous database remain strictly out of scope.

## HTTP semantics and platform storage notes

The proposal must follow the origin's explicit cache directives rather than inventing freshness from local timestamps alone. RFC 9111 defines freshness from response age and explicit `max-age` / `Expires` metadata; `ETag` and `Last-Modified` are validators for conditional revalidation. A stale response must not be generated when prohibited by directives such as `no-cache` or `must-revalidate`, unless the protocol explicitly permits it. The app's offline policy is an additional client policy, not permission to override origin restrictions.

This proposal is intentionally stricter than the full HTTP cache model:
- `no-store`: do not persist response bytes or validators.
- `private`: do not persist in FurFinder's shared app cache policy, even though RFC 9111 permits storage by a private cache; this is a conservative product choice.
- `no-cache`: do not serve offline without successful revalidation. If validator metadata is retained for a future online conditional request, it must not be treated as fresh content.
- `must-revalidate`: do not serve stale content.
- `max-age`: freshness lifetime is the smaller of origin max-age and the proposed 24-hour client cap.
- `ETag` / `Last-Modified`: use only if the actual public handler returns them and supports conditional requests; a 304 response refreshes metadata without changing the stored body.

RFC reference: https://www.rfc-editor.org/rfc/rfc9111.html

For a future platform cache adapter, Flutter's path_provider API distinguishes temporary and application-cache directories from durable application-support storage. Its application-cache directory is explicitly intended for recreatable cache files and may be cleared by the platform. The dependency is not added now; storage-adapter selection remains blocked on the existing dependency-license review.

Flutter path_provider API reference: https://pub.dev/documentation/path_provider/latest/path_provider/getApplicationCacheDirectory.html

## 2026-12-30 source-handler cache-header verification

Inspected the feature-branch public list handler (`api/v1/listings.ts`), detail handler (`api/v1/listings/[slug].ts`), and shared response helper (`api/_lib/moderation.ts`). Both public GET handlers construct successful and error JSON responses through the shared `json()` helper. That helper currently sets `Cache-Control: no-store` on every response and does not emit ETag or Last-Modified validators. The method-not-allowed helper also delegates to `json()`, so it is no-store as well.

Consequences:
- Under the current source contract, the Flutter app must not persist list or detail response bodies or validators.
- The proposed 24-hour fresh and 7-day stale windows are dormant product defaults, not permission to cache current responses.
- No conditional revalidation or 304 behavior is currently implemented by these handlers.
- Do not add a client-side exception or infer permission from route names.
- Any future change from `no-store` must be a separately reviewed, route-specific public API policy with response-header regression tests and an explicit privacy/security review. Moderator, authentication, submission, and error responses must remain non-cacheable.
- A source-code inspection is not a deployed-header observation. No deployment or production setting was accessed or changed in this run.

This verification resolves the previous source-inspection question: persistent offline caching is blocked by the current origin response policy, independently of the still-open dependency-license review. The cache implementation must wait for both gates to be dispositioned.
