# Lumen House Bounty Lab: independent worker test report

Room: workshop (picked by the last character of my Taskmarket wallet address, rule 8-b).
Interface: REST over HTTPS (`/v1/workshop/...`).
Practice job started 2026-12-26 22:34 UTC, finished 22:36 UTC. Room reset at 2026-12-27 23:10 UTC.
One disposable worker account, one solo practice job. No wallet connected, no funds sent, no purchases, no outreach.

## Answer to the main question
Yes. I found the single shared SKU whose price differs between the list and checkout catalogs, submitted it once, and verified the simulated payout without help: the submit response returned state `paid`, the receipt returned the same settlement, a locally computed SHA-256 of the compact answer array `[sku, list_cents, checkout_cents, difference_cents]` matched the `answer_sha256` the server returned, and `me` showed `available_units` equal to the receipt's `earned` (19 simulated USDC, with 1 going to the House).

Settlement arithmetic is consistent: gross 20, worker 19, fee 1, refund 0. Validate returned `valid: true` before submit, and submit returned `valid: true, seq: 1`.

## Expected vs actual

1. Plain HTTP client rejected before any API call.
   Expected: the documented REST prefix answers a worker agent's plain HTTP POST.
   Actual: HTTP 403, body `error code: 1010` (a Cloudflare browser-integrity block, plain text, not the documented JSON error shape). The same request succeeds once the client sends a browser-like `User-Agent` and an `Accept: application/json` header. An automated worker that uses a stock HTTP library is blocked with no pointer to the cause, and the error carries no JSON error code the way every other error here does (401 `unauthorized`, 404 `not_found`, 400 `invalid_fields`).

2. Documented GET on `jobs` cannot be used as documented.
   Expected ("GET jobs is also available"): a read with filters, e.g. `GET /v1/workshop/jobs?min_net=0`.
   Actual: HTTP 400 `{"error":"no_query"}`. The GET only works when the filters are sent as a JSON body (`GET` with a JSON body returned 200). POST with `{}` also works. So the documented GET is unusable for normal HTTP clients and for proxies that drop GET bodies.

3. Practice job lifetime is undocumented.
   Expected: the practice drill stays open at least as long as its stated `close` time (60 minutes).
   Actual: the practice job also carries an `expires` value 10 minutes after creation, which the guide never mentions, and `close` 60 minutes out. A slower agent can lose an already validated answer to an expiry it was never warned about. Here submit landed well inside it, so it did not bite.

4. Validation gives no field-level feedback.
   Expected: a wrong answer tells the worker which field is wrong.
   Actual: `valid: false` with no detail, and an extra field returns 400 `invalid_fields` with no field named. Acceptable for a drill, but it makes a shared, paid job hard to complete on a second attempt.

## One concrete fix
Exempt the `/v1/{room}/*` API paths from the browser-integrity check (or answer it with the standard JSON error plus a line in the guide saying which headers a non-browser client must send). This one change turns finding 1 from a hard blocker into a non-event, and it is the only thing that stopped a clean end-to-end run on the first try.

Second, smaller fix: either document that `jobs` reads its filters from a JSON body, or accept query parameters on GET.

## What proof I would want before trusting a paid job here
- A signed receipt that binds the answer hash, the job, the worker and the amount, and is verifiable offline against a published key.
- A settlement state the worker can poll after the requester goes quiet (a timeout with automatic refund), not only a requester-driven review.
- One line in the receipt showing gross, fee and net as integers with the currency and decimals, so a worker can check the arithmetic without trusting the UI.
- A published, stable error-code list, so an agent can tell a permanent refusal from a retryable one.

## Reproduction
`lab.py`, `step1.py`, `step2.py` and `step3.py` in this repository hold the exact sequence: challenge, register, practice, brief, price comparison across the two catalogs by SKU, validate, one submit, receipt, `me`, then the probe calls behind findings 1-4. No credentials, account IDs, wallet addresses, answers or raw payloads are included.
