# vendorval-sdk (Python)

## Unreleased

### Added

- **New check:** `CheckType` adds `sam_responsibility_records`. It takes a `uei` and says whether federal agencies have records in SAM.gov on the company's performance or integrity, such as a contract ended for default (FAR 9.104-6). A record is `inconclusive`, never a `fail`, because a person has to decide how much it counts.
- **The bank behind a number:** `bank_accounts.validate_iban()` and `validate_us_ach()` returns `bank`, typed as `BankOfAccount`: the name and place of the bank that a routing number, an IBAN or a BIC belongs to, whether it is still open, and whether it is on the US or EU sanctions lists. It comes from public lists and describes the bank, never the account, so `valid` keeps its meaning. Show `bank.source.notice` wherever you show the bank.

## 0.13.0

### Changed

- **The `VerificationBundle` type now covers an answer without a vendor.** When no vendor on file matches and none is added, the API returns `"entity": None` with the results in `checks`, and there is no `verification`. The type is a union of `StoredVerificationBundle` and `UnstoredVerificationBundle`.

### Added

- **New check:** `CheckType` adds `restricted_party_screening`. It compares a company's name with U.S. export control, arms export, limited Treasury sanctions and Chinese military company lists. On its own it needs only `legal_name`, so `identifiers` is now optional in `verifications.create()` and `create_and_wait()`.
- **New check:** `CheckType` adds `federal_contract_terminations`. It takes a `uei` and says whether a federal agency ended one of the company's contracts for default or cause in the last three years.
- **New check:** `CheckType` adds `covered_lobbyist_screening`. It says whether a lobbying firm of the company also lobbies for a company on the Pentagon's Section 1260H list (10 U.S.C. 4663), from the public reports on LDA.gov. On its own it needs only `legal_name`.
- **New check:** `CheckType` adds `sam_representations`. It takes a `uei` and reads what the company itself answers in SAM.gov about debarment, convictions, federal taxes, contracts ended for default, foreign government owners and banned telecom equipment. Nobody confirms these answers.
- **Federal contracts on a vendor's profile:** `entities.retrieve()` returns `federal_contracts`, typed as `FederalContracts`: what agencies awarded the company by fiscal year, and the contracts they ended.
- **A company's own answers on its profile:** `entities.retrieve()` returns `sam_representations`, typed as `SamRepresentations`: the answers, and the owners it names. It is empty until the check ran.
- **New types:** `StoredVerificationBundle`, `UnstoredVerificationBundle` and `UnstoredCheckResult`.

### Fixed

- **`verifications.create_and_wait()` no longer raises a `KeyError` when the answer has no stored verification.** Its checks have already run, so it returns the answer at once: read `bundle.checks`.

## 0.12.0

### Changed (breaking)

- **The certification types now match what the API returns.** The old ones named keys that the API doesn't send, so code that used them compiled and got nothing.
  - `total` on the list is `total_count`.
  - `entity_legal_name` is `entity.legal_name`. `entity` also has the masked `tin` and the `address`.
  - `source` is a string, such as `"ny_dmwbd"`.
  - `id`, `created_at` and `updated_at` are gone. A certification's key is `(entity_id, issuer, cert_number)`.

### Added

- **Certification keys:** `certification_type`, `certification_type_source`, `certifying_state`, `certifying_jurisdiction`, `certifier_vendor_id`, `expired`, and the new `expires_at_kind`, `review_overdue` and `dbe_reevaluation`. `status` is now `"expired"` once a real expiry date has passed; a yearly review that is overdue (DBE, ACDBE, Maryland) leaves it `"active"` and sets `review_overdue`.
- **Certification filters:** `name`, `category`, `certification_type`, `entity_state`, `certifying_state`, `certifying_jurisdiction`, and the identifiers `cage`, `diversity_cert_id`, `contractor_license_id`, `medicaid_provider_id` and `wcb_employer_number`.
- **New value:** `CountryCode` adds `IN` (India), supported through global checks only (LEI and sanctions).
- **Confirmed or not:** a lookup and its candidates have `matched_identifiers`. For each ID that matched, it says whether an authoritative source confirmed it (`verified`), and where it comes from (`source`). New type: `MatchedIdentifier`.

## 0.11.0

### Changed (breaking)

- **Plain `http://` base URLs are refused for hosts other than localhost.** The API key is sent with every request, so the constructor now raises a `VendorvalError` with code `insecure_base_url`. `https://` URLs and `http://` on `localhost`, `*.localhost`, loopback IPs and `[::1]` work as before. For a trusted private network, pass the new `allow_insecure_base_url=True` argument.
- **A key with control characters inside it raises at construction** with code `invalid_api_key_format`, even with `validate_api_key=False`.

### Fixed

- **The API key no longer appears in `APIConnectionError` messages,** or in the repr of the SDK's internal config and request objects.
- **Whitespace around the API key is ignored** when it comes from the argument or from `VENDORVAL_API_KEY`, so a key read from a file with a trailing newline now works. A blank key now counts as missing.

### Documentation

- **Webhook repeats:** after signature verification, skip a delivery whose lowercased `X-ETP-Signature` is already processed, or whose `X-ETP-Delivery-Id` and verified body digest both match a completed delivery. Cache a matching retry's new signature too. The README and example handler describe this best-effort policy and its need for a signed unique event ID to distinguish otherwise identical deliveries.

## 0.10.0

This release brings the SDK in line with the API's current request and response shapes. Several of the old shapes no longer matched what the API accepts or returns, so most of the changes below are breaking. Each one says what to change.

### Added

- **Signed webhook verification for monitors.** `construct_event(payload, headers, secret)` verifies the `X-ETP-Signature: sha256=<hex>` header, an HMAC-SHA256 of `"<X-ETP-Timestamp>.<raw body>"` with the monitor's secret. It compares in constant time and rejects deliveries whose timestamp is more than 300 seconds from now (`tolerance=` changes the window). Deliveries are at-least-once, so use `X-ETP-Delivery-Id` to drop repeats. New exports: `WEBHOOK_SIGNATURE_HEADER`, `WEBHOOK_TIMESTAMP_HEADER`, `WEBHOOK_DELIVERY_ID_HEADER`, `WEBHOOK_EVENT_HEADER` and `DEFAULT_WEBHOOK_TOLERANCE_SECONDS`, plus the payload types `WebhookEvent`, `MonitoringChangesDetectedEvent` and `VerificationCompletedEvent` in `vendorval_sdk.types`.

  ```python
  event = construct_event(request.get_data(), request.headers, monitor_secret)
  if event["event"] == "monitoring.changes_detected":
      for change in event["data"]["changes"]:
          print(change["event_type"])
  ```

- **`monitors.rotate_secret(monitor_id)`** issues a new signing secret for a monitor. Like `monitors.create()`, it returns `webhook_secret` once.
- **`monitors.create()`** returns the `webhook_secret` for that monitor. It is not returned anywhere else, so store it.
- **Offset pagination that follows `has_more`.** `monitors.list()` and `monitors.events()` take `limit` and `offset`. Iterating the returned page, or calling `.all()`, now walks every page instead of stopping after the first. `page.data`, `page.has_more`, `page.total` and `page.next_page()` are available for manual paging.
- **`AsyncPage`**: the async client's list methods return it. Use `async for item in page` and `await page.all()`.
- **`entities.lookup(fields=[...])`** returns only the listed `entity` keys (`LookupEntityField`).
- **`verify_via=`** on `verifications.create()` / `create_and_wait()`. `"fara_only"` reports the entity's FARA filings as one `regulatory_disclosure_check` result without calling providers.
- **New values:** `CheckType` adds `regulatory_disclosure_check` and `small_business_certification`. `CountryCode` adds `GB`, supported through global checks only. `CheckStatus` adds `skipped`.
- **`vv_mcp_` API keys** pass the client-side prefix check.
- New types: `VerificationStatus`, `OverallResult`, `VerificationResultSource`, `Monitor`, `MonitorWithSecret`, `MonitorEvent`, `MonitorFrequency`, `MonitorStatus`, `LookupIdentifierKey`, `VerifyVia`.

### Changed (breaking)

- **Python 3.11 is now the minimum.** `requires-python` moved from `>=3.9` to `>=3.11`, so `pip install -U vendorval-sdk` on Python 3.9 or 3.10 resolves to 0.8.0 instead of failing with a clear message. Both are past end-of-life (3.9 in October 2025, 3.10 in October 2026). Upgrade the interpreter first; 0.8.0 remains installable on 3.9+ if you cannot.
- **`construct_event(payload, headers, secret)`** takes the request headers mapping instead of a signature string, and verifies the `X-ETP-*` scheme above. The API does not send the `vendorval-signature` header (`t=…,v1=…`) that the previous helper expected. Pass the raw body (`bytes` or `str`) and `request.headers`; the lookup is case-insensitive.
- **`monitors.create()`** takes `frequency` (`"daily"`, `"weekly"` or `"monthly"`) and a required `webhook_url`. `cadence` is gone.
- **`monitors.list()`** takes only `limit` and `offset`. The API does not apply a `status` filter.
- **`verifications.list()` is removed** from both clients. The API has no route that lists verifications, so the call could not succeed. Retrieve verifications by ID, or keep the IDs that `verifications.create()` returns.
- **`entities.lookup()` no longer takes `legal_name`.** The API ignored it. To match on a name, pass `identifiers={"name": ...}` with `mode="fuzzy"`.
- **The async client's `providers.list()`, `monitors.list()` and `monitors.events()` return `AsyncPage`.** Iterate with `async for` and call `await page.all()`; plain `for` no longer works on these.
- **`IdentifierType`** no longer includes `name` and `dba`. They are lookup-only match signals; use `LookupIdentifierKey` where they are accepted.
- **`EntityType`** is `corporation`, `llc`, `sole_proprietor`, `partnership`, `government` or `nonprofit`. The API does not return `sole_proprietorship`, `individual` or `other`.
- **`EntityRegion`** is `north_america`, `eu` or `other` (was `european_union`). **`CountryTier`** is `full` or `global_only` (was `limited`).
- **`Verification` and `VerificationResult`** now describe the fields the API returns. `Verification.status` uses `in_progress` and `expired` and `overall_result` adds `partial`. `Verification` gains `completed_at` and `initiated_by` and loses `updated_at` and `idempotency_key`. `VerificationResult` gains `id`, `provider_name`, `source`, `explanation`, `executed_at` and `created_at` and loses `details`.
- **`Page.all()` and iteration cover every page,** not only the first. Use `page.data` for a single page.
- **IDs in URL paths are percent-encoded** (`quote(id, safe="")`) everywhere, including job and usage IDs. An ID containing `/` or `?` can no longer change the request path.
- **`entities.create()` and `monitors.create()` no longer send an `Idempotency-Key`.** The API does not deduplicate these routes, so the key had no effect.
- **The `X-VendorVal-API-Version` header is no longer sent.** The API does not read it. `Accept-Version`, which the API does read, is still sent with the SDK's pinned API version.
- **An explicit `api_key=""` is treated as missing** and raises `missing_api_key`. It no longer falls back to `VENDORVAL_API_KEY`. Omit `api_key` (or pass `None`) to use the environment variable.
- **`construct_event()` raises `ValueError` for a `tolerance` or `now` that is not finite, or a negative `tolerance`.** Such values used to disable the replay check.

### Documentation

- **`addresses.lookup()` is no longer described as free.** API-key calls to it, to `GET /v1/entities` and to `GET /v1/entities/{id}` are metered per API request; see your plan. `addresses.suggest()` is not metered.

## 0.9.0

### Added

- **`bank_accounts.validate_iban()` / `validate_us_ach()`** — structural validation of vendor payment details. Checks an IBAN's check digits and country layout across all 89 countries in the ISO 13616 registry, a BIC's structure, and a US ABA routing number's checksum and assigned Federal Reserve range. Also reports when an IBAN and BIC name different countries, which both being individually valid does not rule out.

  The endpoint is free and stateless. Nothing is stored, and the account number is never persisted or logged.

  **`valid: true` means the details are well-formed and internally consistent, and nothing more.** It is not evidence that the account exists, that it is open, or that it belongs to the vendor named. Confirming those is account ownership verification, which this endpoint does not perform. Every response carries a `disclaimer` restating that — surface it rather than swallowing it.

  ```python
  res = client.bank_accounts.validate_iban(
      iban="DE89 3704 0044 0532 0130 00", bic="DEUTDEFF"
  )
  for f in res["findings"]:
      if not f["valid"]:
          print(f["field"], f["code"], f["message"])
  ```

  A structurally invalid account returns HTTP 200 with `valid: false`. A thrown error means the request itself was malformed.

  New types: `BankValidateRequest`, `BankValidateIbanRequest`, `BankValidateUsAchRequest`, `BankValidateResponse`, `BankValidationFinding`.

- **`status` and `hot_pull` on the lookup response** — the richer outcome field on a lookup. `match` is unchanged and still supported; `status` is what new code should branch on. Values are `cache_hit`, `sync_pulled`, `pending_async` and `not_found`.

  `pending_async` is the one to handle deliberately: it means a live fetch is still running, so `match` reads `not_found` and `entity` is `null` while the answer is still on its way. It is **not** a miss. Poll `hot_pull.poll_url`.

  Both fields are optional and appear only where live pulls are enabled, so treat a missing `status` as "fall back to `match`". New types: `LookupStatus`, `LookupHotPull`.

### Changed (breaking, type-level)

- **`LookupRefresh` corrected.** It previously declared `from_cache`, `age_seconds` and `refreshed_at`. The API does not return those fields, so any code reading them was reading `undefined` at runtime. They are replaced by the seven fields the API actually sends: `policy`, `attempted`, `status`, `stale`, `cached_retrieved_at`, `retrieved_at` and `warning`, with `status` typed as the new `RefreshStatus` union.

  This breaks type checking for code that referenced the old keys, which is the point — that code was already reading nothing. `refresh.status` is worth handling: `cache_fallback` means an upstream call failed and stored data was served instead, with `stale: true` and a `warning` explaining why.

## 0.8.0 — 2026-06-19

**Type-only release** — adds awarding-authority scope filtering on `client.certifications`.

- New `CertificationIssuerScope` Literal (`"state" | "federal" | "international" | "tribal" | "private"`).
- `Certification.issuer_scope: CertificationIssuerScope | None` — populated from the API's `issuer_scope` field.
- `CertificationsResource.list(scope=...)` + `AsyncCertificationsResource.list(scope=...)` — comma-separated multi-select. Pass a single value (`'federal'`) or a list; the SDK joins lists with `,` for the API's wire format.

```python
# Every federal cert across all your entities — the canonical
# "show me my SBA certs" filter. Preferred over the older
# certifying_state="FEDERAL" filter.
federal = client.certifications.list(scope="federal")

# Multi-select (OR within the filter).
both = client.certifications.list(scope=["federal", "state"])
```

Pairs with the corresponding `?scope=` support in the VendorVal API.

## 0.5.0 — 2026-05-12

**Additive release** — adds identifier-resolved scoping params on `client.certifications.list`.

`certifications.list` (sync + async) now accepts `tin`, `uei`, `duns`, `lei`, `vat_id`, `state_entity_id`, and `npi` keyword arguments alongside the existing `entity_id`. Server-side `/v1/certifications` normalizes + hashes + joins the same way `/v1/entities/lookup` does — saves callers a 2-step lookup-then-query flow. Passing multiple identifiers that resolve to different entities → 400.

```python
# Before: 2 round-trips
lookup = client.entities.lookup(identifiers={"tin": "12-3456789"})
certs = client.certifications.list(entity_id=lookup["entity"]["id"])

# After: 1 round-trip
certs = client.certifications.list(tin="12-3456789")
```

## 0.4.0 — 2026-05-12

**Type-only release for the lookup-response reshape.** Coordinated with the VendorVal API's `entity.sources` change.

**Breaking — `Entity["sources"]` shape changed:**

- The legacy `Entity["sources"]: list[Any]` (per-source verification/registration history records) is now `Entity["registrations"]: list[SourceRegistration]`.
- The `Entity["sources"]` field is now `dict[str, dict[str, Any]]` — a map keyed by source name (`ny_dos`, `sam_us`, …) carrying the per-source blocks the API captured for this entity.

```diff
- for src in entity.get("sources", []):  # render history record
+ for reg in entity.get("registrations", []):  # render history record
+ ny_dos_block = entity.get("sources", {}).get("ny_dos")  # verbatim NY DOS fields
```

**New — issuer-qualified identifier inputs:**

`VerifyIdentifierObject` now declares `state_entity_id`, `diversity_cert_id`, `contractor_license_id`, `medicaid_provider_id`, and `wcb_employer_number` as `Union[str, IssuerQualifiedIdentifier]`. Both forms are collapsed to the canonical `"<ISSUER>:<value>"` string server-side.

```python
client.entities.lookup(
    identifiers={
        "tin": "12-3456789",
        "state_entity_id": {"value": "1234567", "issuer": "NY-DOS"},
        # or equivalently:
        # "state_entity_id": "NY-DOS:1234567",
    },
)
```

## 0.2.0 — 2026-05-05

**Breaking:** Renamed PyPI distribution from `vendorval` to `vendorval-sdk` and import path from `vendorval` to `vendorval_sdk` to avoid collisions with the `vendorval` Frappe app and other downstream packages that want to claim the `vendorval` namespace. Update consumers:

```diff
- pip install vendorval
+ pip install vendorval-sdk
```

```diff
- from vendorval import Vendorval
+ from vendorval_sdk import Vendorval
```

The public class names (`Vendorval`, `AsyncVendorval`, error types, `construct_event`, …) and their behavior are unchanged.

**New — country-aware SDK surface:**

- `IdentifierType` extended with `vat_id`; `CheckType` extended with `vat_validation`, `lei_validation`, `sanctions_screening`.
- New `CountryCode`, `EntityRegion`, `CountryTier` types and a typed `SupportedCountrySummary` / `SupportedCountriesResponse` pair mirroring `/v1/meta/countries`.
- New `MetaResource` exposing `client.meta.list_supported_countries()` and `client.meta.get_supported_country(code)` (sync + async).
- `entities.lookup` / `verifications.create` accept an optional `country` parameter that is forwarded to the API.
- New `CountryError` (subclass of `ValidationError`) wired into the response-to-error mapping for the five 422 codes: `country_required`, `country_not_supported`, `identifier_not_supported_for_country`, `check_not_supported_for_country`, `country_mismatch`. Plain 422 responses now map to `ValidationError` so non-country semantic violations inherit the same catch-all behavior.

## 0.1.0 — Unreleased

Initial public release.

- `Vendorval` (sync) and `AsyncVendorval` (async) clients with `api_key` / `base_url` / `timeout` / `max_retries` options.
- Resources: `entities`, `verifications` (incl. `create_and_wait`), `monitors`, `providers`, `usage`, `jobs`.
- Auto-retry on `429` and `5xx` honoring `retry-after` and `x-ratelimit-reset`.
- Auto-generated idempotency keys for retried POSTs to verification endpoints.
- Typed errors: `AuthenticationError`, `PermissionError`, `ValidationError`, `RateLimitError`, `NotFoundError`, `ConflictError`, `ProviderError`, `APIError`.
- `request_id` exposed on every response and error.
- Forward-compatible `webhooks.construct_event` (placeholder until outbound delivery ships).
