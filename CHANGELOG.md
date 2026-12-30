# Changelog

This file is an aggregate index. Per-package changelogs live alongside each package:

- [`packages/node/CHANGELOG.md`](./packages/node/CHANGELOG.md)
- [`packages/python/CHANGELOG.md`](./packages/python/CHANGELOG.md)

## 2026-12-29

- **Restricted party screening, federal contracts, and answers without a vendor** (Node 0.13.0 + Python 0.13.0). Breaking for typed code. `CheckType` adds `restricted_party_screening`, which screens a company name and needs no identifiers, `federal_contract_terminations`, which takes a `uei`, `covered_lobbyist_screening`, which also needs only a name, and `sam_representations`, which takes a `uei`. A vendor's profile has `federal_contracts` and `sam_representations`. `VerificationBundle` covers the answer for a vendor that isn't on file, which has results in `checks` and no `verification`; `createAndWait` / `create_and_wait` return it instead of failing. See each package's changelog.
- **Certification types that match the API** (Node 0.12.0 + Python 0.12.0). Breaking for typed code: `total` is `total_count`, `entity_legal_name` is `entity.legal_name`, `source` is a string, and `id`, `created_at` and `updated_at` are gone, because the API never sent the old names. Adds the certification type, the certifying state and jurisdiction, `expired`, `expires_at_kind`, `review_overdue` and `dbe_reevaluation`, and the filters that `GET /v1/certifications` accepts. `CountryCode` gains `IN`, and lookups gain `matched_identifiers`. See each package's changelog.

## 2026-11-05

- **Credential and transport handling** (Node 0.11.0 + Python 0.11.0). Breaking. Constructors now reject plain HTTP for non-loopback hosts unless a trusted private network explicitly opts out with `allowInsecureBaseUrl` / `allow_insecure_base_url`. Keys containing embedded control characters are rejected at construction, and Node's `client.options.apiKey` is no longer enumerable. See each package's changelog for migration details.
- API keys are trimmed, redacted from transport errors, and kept out of internal Python object representations.
- Webhook examples bind unsigned delivery IDs to verified body digests and cache authenticated signatures. Distinct deliveries with identical bodies signed in the same second still need a unique event ID in the signed payload; example deduplication remains best-effort.

## 2026-10-09

- **API alignment** (Node 0.10.0 + Python 0.10.0). Breaking. Monitors take `frequency` and `webhook_url`, return a per-monitor `webhook_secret` once, and gain `rotateSecret` / `rotate_secret`. `constructEvent` / `construct_event` verify the API's signed deliveries (`X-ETP-Signature` over `<timestamp>.<body>`, `X-ETP-Timestamp`, a 300-second tolerance) and now take the request headers. List methods follow `has_more` with offset pagination. `verifications.list()` and lookup's `legal_name` are removed. The enums (`EntityType`, `EntityRegion`, `CountryTier`, `IdentifierType`, `CheckType`, `CountryCode` with `GB`, `CheckStatus`) and the `Verification`, `VerificationResult`, `Monitor` and `MonitorEvent` shapes match the API. `vv_mcp_` keys are accepted. Both packages gain request-shape contract tests against `specs/openapi.json`, and the type-parity check now compares enum values. See the per-package changelogs for migration notes. This release also raises both runtime floors: Python to `>=3.11` (was `>=3.9`) and Node to `>=20` (was `>=18`). On Python 3.9 or 3.10, `pip install -U vendorval-sdk` silently resolves to 0.8.0 rather than erroring, so pin `vendorval-sdk>=0.10.0` to make the mismatch visible.

## 2026-09-24

- **Bank account validation and the corrected `LookupRefresh` shape** (Node 0.9.0 + Python 0.9.0). Adds `bankAccounts.validate()` (Python: `validate_iban()` / `validate_us_ach()`), the lookup response's `status` and `hot_pull` fields, and replaces `LookupRefresh`'s fields with the ones the API returns.

## 2026-06-19

- **Certification issuer scope** (Node 0.8.0 + Python 0.8.0). Type-only. Adds `CertificationIssuerScope`, `Certification.issuer_scope` and the `scope` filter on `certifications.list`.

## 2026-05-14

- **`entity.regulatory_disclosures[]`** (Node 0.7.0 + Python 0.7.0). Adds a new `RegulatoryDisclosure` type (Node `interface` + Python `TypedDict`) and an optional `regulatory_disclosures` array on `Entity`. Type-only release coordinated with a corresponding change in the VendorVal API that adds the regulatory-disclosures surface to the lookup response.

  A third lane on the lookup response — distinct from `exclusions` (procurement bars) and `classifications` (self-declared statements). Disclosures are externally-mandated public filings the entity stays bid-eligible under. First source: DOJ FARA — each row is one registrant↔foreign-principal binding; a registrant with N principals lands as N rows sharing `registration_number`.

  Field is optional and populated only when the API has disclosure data for the entity. Empty array otherwise.

## 2026-05-13

- **Certification.entity_legal_name** (Node 0.6.0 + Python 0.6.0). Type-only release: the `Certification` shape gains `entity_legal_name?: string | null` to mirror the new field on `/v1/certifications`. Callers can now render the human-readable entity name alongside `entity_id` without a follow-up `/v1/entities/lookup` per row. Field is nullable — the API returns null when the entity record is missing.

## 2026-05-12

- **Certifications identifier-resolved scoping** (Node 0.5.0 + Python 0.5.0). Adds `tin`, `uei`, `duns`, `lei`, `vat_id`, `state_entity_id`, and `npi` params on `certifications.list`. Server-side `/v1/certifications` already supported these; this release exposes them through the SDK signatures. Saves callers the 2-step lookup-then-query flow.

- **Lookup-response reshape** (Node 0.4.0 + Python 0.4.0). Type-only release coordinated with the VendorVal API's `entity.sources` change. Breaking: `Entity.sources` repurposed from an `Array<…>` of per-source registration history records (now `Entity.registrations`) to a `Record<string, Record<string, unknown>>` map of per-source blocks keyed by source name. Also adds typed issuer-qualified identifier inputs (`state_entity_id`, `diversity_cert_id`, `contractor_license_id`, `medicaid_provider_id`, `wcb_employer_number`) accepting either `"<ISSUER>:<value>"` strings or `{value, issuer}` objects.

## 2026-05-08

- **Tier A entity fields + tightened `LookupResponse.match` union** (#5). The Node `Entity` interface (`packages/node/src/types/shared.ts`) and the Python `Entity` TypedDict (`packages/python/src/vendorval_sdk/types.py`) gain `dba_name`, `website_url`, and `state_of_incorporation` (all `string | None`). Node `LookupResponse.match` tightened from `"found" | "not_found" | "ambiguous" | "fuzzy"` to the actual API contract `"exact" | "fuzzy" | "not_found"`; `confidence` documented as fuzzy-only.
- Both packages stay at 0.2.x — types-only change, additive.

## 2026-05-05

- First public release on npm and PyPI as `vendorval-sdk` (Node v0.2.0, Python v0.2.0).
- Includes the package rename from `vendorval` and the country-aware surface (`vat_id`, `vat_validation`, `lei_validation`, `sanctions_screening`, `meta.listSupportedCountries`, `CountryError`).
