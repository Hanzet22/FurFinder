# FurFinder — Privacy-Safe Observability Design

**Status:** design and implementation contract only. No telemetry SDK, exporter, log sink, analytics tracker, database table, or runtime instrumentation is implemented by this document.

**Scope:** rounds 236–241 of the 200–250 platform roadmap. Applies to public directory APIs, listing intake, moderation routes, the web client, and future read-only mobile clients.

## Goals and non-goals

Observability must help maintain service reliability and investigate security failures without turning FurFinder into a visitor-tracking system.

Goals:
- Diagnose request failures, latency, availability, and bounded security events.
- Correlate one request across trusted server components without identifying a visitor.
- Keep metric dimensions predictable and low-cardinality.
- Make sensitive-data exclusion testable before any exporter is enabled.

Non-goals:
- User analytics, advertising attribution, session replay, heatmaps, fingerprinting, or cross-site tracking.
- Recording individual browsing histories, searches, listing views, or community membership.
- Collecting attendee/member rosters, private contacts, precise location, or profiles from crawled sources.
- Using telemetry as a substitute for the moderation audit trail.

## Round plan

| Round | Deliverable | Acceptance evidence |
|---|---|---|
| 236 | Event and purpose inventory | Every proposed event has an operational/security purpose, owner, fields, and retention class; unjustified events are rejected |
| 237 | Request correlation contract | Server-generated opaque request ID; validated propagation rules; no account/session identifier used as a correlation key |
| 238 | Structured server-log schema | Strict field allowlist, UTC timestamp, severity, event name, service version, route template, outcome and bounded error code |
| 239 | HTTP metrics contract | Request-duration histogram and bounded dimensions; no visitor- or record-specific labels |
| 240 | Redaction and regression-test specification | Canary tests prove secrets, personal data, request bodies and raw URLs do not reach logs, traces or metrics |
| 241 | Retention, access and incident runbook | Per-class retention decision, least-privilege access, access audit, deletion/expiry and logging-failure behavior documented |

## Correlation contract

- Generate a cryptographically random opaque request identifier at the trusted server boundary.
- Accept an inbound correlation identifier only if it matches a documented strict syntax and length bound; otherwise replace it.
- Never use account IDs, profile IDs, emails, IP addresses, cookies, session IDs, or authentication tokens as request IDs.
- Return the request ID in a response header such as `X-Request-ID` so support can correlate a user-reported failure without asking for account details.
- Do not persist a visitor-level identifier across requests. Request correlation is short-lived and request-scoped.
- If distributed tracing is later adopted, propagate trace context only between trusted services and keep baggage disabled unless a separately reviewed allowlist exists.

## Structured event schema

Use JSON records with an explicit allowlist. Candidate fields:

| Field | Rule |
|---|---|
| `timestamp` | Server timestamp in UTC |
| `severity` | Fixed vocabulary: DEBUG, INFO, WARN, ERROR |
| `event_name` | Fixed, reviewed event name |
| `service.name` / `service.version` | Static deployment metadata |
| `request_id` | Opaque request-scoped identifier |
| `http.request.method` | Normalized known method |
| `http.route` | Framework route template only, never raw path |
| `http.response.status_code` | Numeric status |
| `event.outcome` | Fixed vocabulary such as success, denied, invalid, failure |
| `error.type` | Bounded internal error category; no exception message by default |

Do not serialize request, response, user, listing, moderation, or provider objects. Do not log request/response bodies, submitted listing text, report descriptions, moderation notes, search terms, raw query strings, or arbitrary exception messages. Security events should be narrowly selected (for example, authorization denial or invalid input) and summarized with fixed reason codes.

## HTTP metrics

Use the OpenTelemetry HTTP server duration histogram (`http.server.request.duration`, seconds) as the baseline if/when instrumentation is implemented.

Allowed dimensions are limited to:
- normalized HTTP method;
- static route template;
- response status code;
- a documented bounded error category, only when needed.

Never use request IDs, trace IDs, profile/listing IDs, search terms, full URLs, query strings, IP addresses, email addresses, user-agent strings, or arbitrary exception text as metric attributes. If a route template is unavailable, omit the route attribute; do not substitute a raw URI. Define and enforce a cardinality budget before enabling a backend.

## Data that must not enter telemetry

Always exclude:
- passwords, access/refresh tokens, API keys, cookies, authorization headers, session identifiers and database connection strings;
- email addresses, telephone numbers, account identifiers, profile handles and other direct identifiers;
- private messages, submission bodies, report bodies, moderation notes and listing descriptions;
- precise location, IP addresses, full user-agent strings, referrer URLs and raw query parameters;
- sensitive personal attributes, inferred traits, minors' personal data, and any data collected without a valid purpose and required consent.

Prefer prevention at the source over post-export redaction. Use allowlists rather than blocklists. Any browser-side telemetry proposal must receive a separate privacy review; session replay and automatic form/network capture are out of scope.

## Retention, access and operations

- Do not select a universal retention duration in code. Before implementation, document a purpose-based retention schedule for each class (operational logs, security events, aggregate metrics), considering applicable law, provider limits and incident-response needs.
- Apply least-privilege access to telemetry storage and dashboards; audit access and protect logs in transit and at rest.
- Set expiry/deletion for each class and include backups in the retention decision.
- Define behavior when the log exporter is unavailable: application requests must continue; telemetry failure must not expose data to clients or recursively flood logs.
- Keep telemetry separate from the moderation audit log, which has its own integrity, access and retention requirements.

## Required regression tests before implementation ships

1. Seed test requests with canary email, phone-like string, profile handle, search term, token, cookie, authorization header and body text; assert none appear in emitted logs, spans, metrics or exporter payloads.
2. Verify raw path values and query strings never become route attributes or metric labels.
3. Verify route and error dimensions are drawn only from fixed allowlists and remain within the documented cardinality budget.
4. Verify request IDs are newly generated per request, bounded, opaque and do not encode user or record data.
5. Verify logging/exporter failures do not change API response correctness or leak stack traces.
6. Verify telemetry access is restricted and access events are auditable before enabling a hosted sink.
7. Verify no telemetry is emitted from opt-out or consent-gated client features; server-side reliability metrics must remain aggregate and purpose-limited.

## Implementation boundary

This design authorizes documentation and local synthetic tests only. It does not authorize a telemetry vendor, browser tracking, a new Supabase table, SQL/DDL, migration, production data write, environment-variable change, deployment, or production release. Implement each runtime slice in a separate reviewed change after its data flow and retention owner are approved.

## References

- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- OpenTelemetry — Handling sensitive data: https://opentelemetry.io/docs/security/handling-sensitive-data/
- OpenTelemetry — HTTP metrics semantic conventions: https://opentelemetry.io/docs/specs/semconv/http/http-metrics/
- OpenTelemetry — HTTP semantic conventions: https://opentelemetry.io/docs/specs/semconv/http/
