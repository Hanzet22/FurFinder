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
