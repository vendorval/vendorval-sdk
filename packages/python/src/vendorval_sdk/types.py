"""Public type aliases mirroring the API response shapes.

Kept loose where the API surface is unstable. Consumers can `cast` to these
TypedDicts for editor support without committing to strict shapes.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Literal, NotRequired, TypedDict

# Identifier types the API stores and accepts in the `{type, value}` form
# (`entities.create`, the list form of `verifications.create`) and reports in
# `meta.list_supported_countries()`. `name` and `dba` are not identifiers:
# they are fuzzy-match signals accepted only by `entities.lookup`.
IdentifierType = Literal[
    "tin",
    "uei",
    "duns",
    "cage",
    "lei",
    # `state_registration` is a deprecated alias for `state_entity_id`.
    # Both are accepted by the API.
    "state_registration",
    # Issuer-qualified identifier types (`"<ISSUER>:<value>"`).
    "state_entity_id",
    "diversity_cert_id",
    "contractor_license_id",
    "medicaid_provider_id",
    "wcb_employer_number",
    "npi",
    "vat_id",
    "domain",
    "phone",
]
# Keys accepted in `entities.lookup(identifiers=...)`: every identifier type
# plus the name signals.
LookupIdentifierKey = Literal[
    "tin",
    "uei",
    "duns",
    "cage",
    "lei",
    "state_registration",
    "state_entity_id",
    "diversity_cert_id",
    "contractor_license_id",
    "medicaid_provider_id",
    "wcb_employer_number",
    "npi",
    "vat_id",
    "domain",
    "phone",
    "name",
    "dba",
]
CheckType = Literal[
    "sam_registration",
    "sam_exclusion",
    "uei_validation",
    "tin_match",
    "vat_validation",
    "lei_validation",
    "sanctions_screening",
    # Compares the name with U.S. lists of parties to be careful with: export
    # control, arms export, limited Treasury sanctions and Chinese military
    # companies (Section 1260H). Needs only `legal_name`.
    "restricted_party_screening",
    # Looks a `uei` up in the public record of federal contracts: did an agency
    # end a contract of the company for default or cause in the last three years?
    "federal_contract_terminations",
    # Compares the name with the public lobbying reports on LDA.gov: does a
    # lobbying firm of the company also lobby for a company on the Section 1260H
    # list (10 U.S.C. 4663)? Needs only `legal_name`.
    "covered_lobbyist_screening",
    # Reads what the company itself answers in SAM.gov, by `uei`: debarment,
    # convictions, taxes, contracts ended for default, foreign government
    # owners. Nobody confirms these answers.
    "sam_representations",
    # Looks a `uei` up in SAM.gov: do federal agencies have records on the
    # company's performance or integrity (FAR 9.104-6)? Never a `fail`: a
    # record is `inconclusive`, because a person has to weigh it.
    "sam_responsibility_records",
    "usps_address",
    # Reads the entity's public regulatory filings (FARA today). Used by
    # `verify_via="fara_only"`; makes no external call.
    "regulatory_disclosure_check",
    # Reports the entity's active SBA small-business certifications from
    # VendorVal's reconciled certification data. Cached-only.
    "small_business_certification",
]

# ISO 3166-1 alpha-2 country codes the API currently supports. The full
# list is also discoverable at runtime via `client.meta.list_supported_countries()`.
CountryCode = Literal[
    "US",
    # United Kingdom and India. Supported through global checks only (tier "global_only").
    "GB", "IN",
    # EU 27
    "AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI",
    "FR", "GR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT",
    "NL", "PL", "PT", "RO", "SE", "SI", "SK",
]
# Coarse grouping returned by `meta.list_supported_countries()`. GB and IN are "other".
EntityRegion = Literal["north_america", "eu", "other"]
# "full": at least one country-specific provider (SAM.gov, IRS, VIES, ...).
# "global_only": supported only through global checks (LEI and sanctions).
CountryTier = Literal["full", "global_only"]
VerificationMode = Literal["cached", "realtime"]
EntityType = Literal[
    "corporation",
    "llc",
    "sole_proprietor",
    "partnership",
    "government",
    "nonprofit",
]
LookupMode = Literal["exact", "fuzzy"]
SamRefreshMode = Literal["auto", "force", "never"]
# `providers` (default) runs `checks` against the verification providers.
# `fara_only` reports the entity's FARA filings as a single
# `regulatory_disclosure_check` result; `checks` is ignored.
VerifyVia = Literal["providers", "fara_only"]
MonitorFrequency = Literal["daily", "weekly", "monthly"]
MonitorStatus = Literal["active", "paused", "cancelled"]
# Top-level `entity` keys `entities.lookup(fields=...)` can select. `id` and
# `object` are always returned.
LookupEntityField = Literal[
    "legal_name",
    "normalized_name",
    "dba_name",
    "website_url",
    "state_of_incorporation",
    "entity_type",
    "legal_structure",
    "sector",
    "status",
    "country",
    "confidence",
    "identifiers",
    "sam_gov",
    "addresses",
    "registrations",
    "sources",
    "field_attribution",
    "classifications",
    "regulatory_disclosures",
    "created_at",
    "updated_at",
]


class IdentifierInput(TypedDict):
    type: IdentifierType
    value: str


class IssuerQualifiedIdentifier(TypedDict):
    """Explicit issuer-qualified identifier value.

    The five identifier types whose value is meaningless without an issuer
    (state_entity_id, diversity_cert_id, contractor_license_id,
    medicaid_provider_id, wcb_employer_number) accept either this dict OR a
    string with the issuer encoded inline as ``"<ISSUER>:<value>"``
    (e.g. ``"NY-DOS:1234567"``). The API collapses both forms to the
    canonical ``"<ISSUER>:<value>"`` string before lookup.
    """

    value: str
    issuer: str


IssuerQualifiedIdentifierInput = str | IssuerQualifiedIdentifier


# Object-keyed identifier input accepted by `/v1/verify` (e.g. `{"uei": "..."}`).
# Mirrors the keys the API allows — `name` and `dba` are fuzzy-lookup helpers,
# not identifiers, so they're excluded here.
class VerifyIdentifierObject(TypedDict, total=False):
    uei: str
    tin: str
    duns: str
    cage: str
    lei: str
    vat_id: str
    state_registration: str
    domain: str
    phone: str
    # Issuer-qualified identifiers. Each accepts either an embedded
    # `"<ISSUER>:<value>"` string or an explicit
    # `{"value": ..., "issuer": ...}` dict.
    state_entity_id: IssuerQualifiedIdentifierInput
    diversity_cert_id: IssuerQualifiedIdentifierInput
    contractor_license_id: IssuerQualifiedIdentifierInput
    medicaid_provider_id: IssuerQualifiedIdentifierInput
    wcb_employer_number: IssuerQualifiedIdentifierInput
    npi: str


class SupportedCountrySummary(TypedDict):
    code: CountryCode
    name: str
    region: EntityRegion
    tier: CountryTier
    available_identifiers: list[IdentifierType]
    available_checks: list[CheckType]


class SupportedCountriesResponse(TypedDict):
    object: Literal["list"]
    total_count: int
    data: list[SupportedCountrySummary]


class CountryErrorDetails(TypedDict, total=False):
    """Structured `details` payload on the five 422 country routing errors.

    See https://docs.vendorval.com/api-reference/errors for the full envelope.
    """

    country_resolved: str
    identifiers_seen: list[str]
    recommended_action: str
    supported_countries: list[str]
    candidates: list[Mapping[str, Any]]


# `/v1/verify` accepts identifiers as either the recommended object form
# (e.g. `{"uei": "..."}`) or the legacy list of `{type, value}` pairs.
# All five variants are listed because `list[...]` is invariant in Python
# typing — `list[dict[str, str]]` is not assignable to `list[Mapping[str, str]]`
# even though `dict` is a `Mapping`. This single alias is the canonical type
# used everywhere identifiers cross a public method boundary.
VerifyIdentifiers = (
    VerifyIdentifierObject
    | Mapping[str, str]
    | list[IdentifierInput]
    | list[Mapping[str, str]]
    | list[dict[str, str]]
)


class AddressInput(TypedDict, total=False):
    line_1: str
    line_2: str
    city: str
    state: str
    postal_code: str
    country: str


class IdentifierRecord(TypedDict, total=False):
    id: str
    entity_id: str
    type: IdentifierType
    value: str
    verified: bool
    confidence: float
    issuer: str | None
    source: str | None
    first_seen_at: str
    last_seen_at: str


# One per-source verification/registration history record. Previously
# returned on `entity["sources"]`; it now lives on
# `entity["registrations"]` because `sources` was repurposed to carry
# per-source blocks (see `Entity.sources` below).
SourceRegistration = dict[str, Any]


class Entity(TypedDict, total=False):
    object: Literal["entity"]
    id: str
    legal_name: str
    normalized_name: str
    entity_type: EntityType
    status: str
    country: str
    confidence: float
    # Enrichment fields populated from authoritative-source data (e.g.
    # SAM.gov). Null until the entity has been enriched.
    dba_name: str | None
    website_url: str | None
    state_of_incorporation: str | None
    created_at: str
    updated_at: str
    identifiers: list[IdentifierRecord]
    addresses: list[Any]
    sam_gov: Any | None
    # Per-source verification/registration history. Renamed from the legacy
    # top-level `sources` field — that name now holds the per-source block
    # map below.
    registrations: list[SourceRegistration]
    # Per-source blocks keyed by source name (`ny_dos`, `sam_us`, etc.).
    # Each value is the source-specific block the API captured for this
    # entity, carrying `retrieved_at` plus the source's verbatim fields.
    # Empty `{}` until the API has data from at least one source.
    sources: dict[str, dict[str, Any]]
    # Per-attribute provenance. Maps an entity field name (`legal_name`,
    # `dba_name`, `website_url`, `state_of_incorporation`) to the source id
    # that most recently wrote it. Empty `{}` until attribution data is
    # available.
    field_attribution: dict[str, str]
    # Public regulatory disclosures attached to the entity. A third lane
    # distinct from exclusions (procurement bars) and classifications
    # (self-declared statements) — these are externally-mandated filings
    # (FARA today, federal lobbying / state ethics planned). Empty `[]`
    # until disclosure data is available for the entity.
    regulatory_disclosures: list[RegulatoryDisclosure]
    # What federal agencies awarded the entity's UEI, from USAspending.gov.
    # Only `entities.retrieve` returns it. None without a UEI.
    federal_contracts: FederalContracts | None
    # What the company says about itself in SAM.gov. Only `entities.retrieve`
    # returns it. None until the check `sam_representations` ran for its UEI.
    sam_representations: SamRepresentations | None


class FederalAwardsOfYear(TypedDict):
    """One agency's awards in one fiscal year, which starts on October 1 of the year before."""

    fiscal_year: int
    department: str
    agency: str
    new_awards: int
    obligated_usd: float
    last_action_on: str


class EndedFederalContract(TypedDict):
    """A federal contract that an agency ended for default or cause."""

    award_id: str
    parent_award_id: str | None
    kind: Literal["default", "cause"]
    ended_on: str
    # The day of a later ending for the government's convenience, which may
    # take this one back.
    later_convenience_on: str | None
    department: str
    agency: str
    award_url: str


class FederalContracts(TypedDict):
    """A company's federal contracts in the last three to four fiscal years."""

    source: Literal["usaspending"]
    uei: str
    # The first and the last day of the record (YYYY-MM-DD).
    covers_from: str
    covers_until: str
    # Contracts and orders won in that time.
    new_awards: int
    # Money committed less what was taken back, so it can be negative.
    obligated_usd: float
    awards_by_year: list[FederalAwardsOfYear]
    # Newest first.
    ended_for_performance: list[EndedFederalContract]


class SamForeignGovernment(TypedDict):
    """A foreign government with a stake in a company (DFARS 252.209-7002)."""

    government: str
    entity: str | None
    interest: str | None
    ownership: str | None


class SamAnswer(TypedDict):
    """One of a company's own answers in SAM.gov."""

    # The rule that asks, such as `52.209-5`.
    provision: str
    # The question within the rule, such as `a.1.i.A`. Empty when it has only one.
    section: str
    question: str | None
    # In the words of SAM.gov.
    answer: str
    foreign_governments: list[SamForeignGovernment]


class SamOwner(TypedDict):
    """An owner that a company names in SAM.gov."""

    name: str
    # A CAGE code, or the NCAGE code of a company outside the United States.
    cage_code: str | None
    is_foreign: bool


class SamRepresentations(TypedDict):
    """A company's own answers to the questions of the federal contract rules.

    Nobody confirms them.
    """

    source: Literal["sam_gov"]
    uei: str
    registration_status: Literal["active", "expired", "suspended", "pending"]
    # YYYY-MM-DD
    expires_on: str | None
    # The owner directly above the company, and the one at the top.
    immediate_owner: SamOwner | None
    highest_owner: SamOwner | None
    answers: list[SamAnswer]
    retrieved_at: str


class RegulatoryDisclosure(TypedDict, total=False):
    """One public regulatory filing attached to an entity.

    First source: DOJ FARA. Each row represents one
    registrant↔foreign-principal binding. A registrant with N
    principals lands as N rows sharing `registration_number` but with
    distinct ids.

    FARA registrants stay bid-eligible — the disclosure is regulatory
    transparency, not a bar. Procurement teams that key on
    `exclusions` filter "barred"; teams that key on
    `regulatory_disclosures` filter "needs additional review."

    Future regulatory feeds (federal lobbying, state ethics) widen
    `source` and `disclosure_type` (closed sets on the API side that
    widen with each new feed).
    """

    id: str
    source: str
    """Currently `"fara_doj"`; widens with each new regulatory feed."""

    disclosure_type: str
    """Currently `"foreign_agent"`; widens with each new feed."""

    registration_number: str
    """Agency-side filing identifier (FARA Registration Number)."""

    # Denormalized for the common FARA shape. Future disclosure types
    # may leave these null and surface their own fields on the raw row
    # stored server-side.
    foreign_principal_name: str | None
    foreign_principal_country: str | None
    foreign_principal_registration_date: str | None  # YYYY-MM-DD
    foreign_principal_termination_date: str | None  # null while active
    foreign_principal_address: dict[str, Any] | None

    created_at: str
    updated_at: str


# Per-check result status. The SDK sends `Accept-Version` (see
# `_request.py`) so the API returns the widened enum (`clear` /
# `exact_match` / `probable_match`) verbatim instead of aliasing it to the
# legacy values. `skipped` means the entity lacked the identifier the check
# needs.
CheckStatus = Literal[
    "pass",
    "fail",
    "inconclusive",
    "error",
    "pending",
    "clear",
    "exact_match",
    "probable_match",
    "skipped",
]

VerificationStatus = Literal["pending", "in_progress", "completed", "failed", "expired"]

# Roll-up across every check. `partial` means some checks passed and others
# did not reach a definitive pass. None until the verification completes.
OverallResult = Literal["pass", "fail", "partial", "inconclusive"]


class VerificationResultSource(TypedDict, total=False):
    name: str
    display_name: str
    retrieved_at: str
    record_reference: str | None
    confidence: float
    mapping_version: str
    freshness: Literal["daily_sync", "realtime", "manual_upload"]
    raw_available: bool


class VerificationResult(TypedDict, total=False):
    id: str
    check_type: CheckType
    status: CheckStatus
    confidence: float | None
    explanation: str | None
    provider_name: str
    origin: str | None
    determinism: str | None
    data_freshness_seconds: int | None
    evidence_uri: str | None
    executed_at: str | None
    created_at: str
    source: VerificationResultSource


class Verification(TypedDict, total=False):
    object: Literal["verification"]
    id: str
    entity_id: str
    status: VerificationStatus
    mode: VerificationMode
    checks_requested: list[CheckType]
    overall_result: OverallResult | None
    initiated_by: str | None
    webhook_url: str | None
    completed_at: str | None
    created_at: str
    results: list[VerificationResult]


class UnstoredCheckResult(TypedDict, total=False):
    """The answer of a check that isn't stored, because it goes with no vendor on file."""

    check_type: CheckType
    status: CheckStatus
    confidence: float | None
    explanation: str | None
    provider_name: str
    origin: str | None


class StoredVerificationBundle(TypedDict):
    """The answer about a vendor on file, with the stored verification."""

    object: Literal["verification_bundle"]
    livemode: NotRequired[bool]
    entity: Entity
    # True when this request added the vendor.
    entity_created: NotRequired[bool]
    verification: Verification


class UnstoredVerificationBundle(TypedDict):
    """The answer when no vendor on file matches and none was added.

    Its checks have run, and `checks` has their results. There is no
    verification to fetch or poll.
    """

    object: Literal["verification_bundle"]
    livemode: NotRequired[bool]
    entity: None
    entity_created: Literal[False]
    # Why no vendor was added, such as "not_authoritatively_confirmed".
    not_created_reason: str
    checks: list[UnstoredCheckResult]


VerificationBundle = StoredVerificationBundle | UnstoredVerificationBundle


# ─── Certifications ──────────────────────────────────────────────────────

CertificationStatus = Literal[
    "active",
    "pending",
    "expired",
    "suspended",
    "revoked",
    "denied",
    "not_certified",
]

# Coarse geographic + sector scope of the awarding authority. Mirrors
# the API's `?scope=` filter on GET /v1/certifications.
#
# Today `state` (state UCP issuers) and `federal` (SBA 8(a) / HUBZone /
# SDB / AbilityOne / 8(a) JV) carry data; the other three are reserved
# for future sources.
CertificationIssuerScope = Literal[
    "state",
    "federal",
    "international",
    "tribal",
    "private",
]

ClassificationCategory = Literal[
    "small_business",
    "minority_owned",
    "women_owned",
    "veteran_owned",
    "service_disabled_veteran",
    "disability_owned",
    "lgbt_owned",
]

ClassificationEthnicSubcategory = Literal[
    "african_american",
    "hispanic_american",
    "asian_pacific_american",
    "subcontinent_asian_american",
    "native_american",
    "other",
]


class Classification(TypedDict, total=False):
    category: ClassificationCategory
    # Meaningful only when category == "minority_owned". The API enforces
    # this — every minority_owned classification carries a subcategory; no
    # other category does.
    ethnic_subcategory: ClassificationEthnicSubcategory | None
    raw_label: str


# The certification program.
CertificationType = Literal[
    "DBE",
    "ACDBE",
    "MBE",
    "WBE",
    "SBE",
    "VBE",
    "SDVOB",
    "VOSB",
    "EDWOSB",
    "WOSB",
    "8(A)",
    "HUBZONE",
    "SDB",
    "ABILITY_ONE",
    "JOINT_VENTURE",
    "SMALL_BUSINESS",
    "OTHER",
]

# What `expires_at` means. "expiry": the certification ends on that date.
# "annual_review": the firm owes its yearly paperwork by then and stays
# certified until the certifier removes it (DBE, ACDBE and Maryland's programs).
CertificationDateKind = Literal["expiry", "annual_review"]

# Whether the state's directory marks a DBE or ACDBE firm as re-evaluated under
# USDOT's rule. "unknown": the directory publishes no such mark.
DbeReevaluation = Literal["re_evaluated", "not_marked", "unknown"]


class CertificationEntityAddress(TypedDict):
    line_1: str | None
    line_2: str | None
    city: str | None
    state: str | None
    postal_code: str | None
    country: str | None


class CertificationEntity(TypedDict):
    """The certified firm, so that no second lookup is needed to show it."""

    id: str
    legal_name: str | None
    # Masked: "****1234".
    tin: str | None
    address: CertificationEntityAddress | None


class Certification(TypedDict, total=False):
    """A certification has no id of its own in the response.

    Its natural key is ``(entity_id, issuer, cert_number)``.
    """

    object: Literal["certification"]
    entity_id: str
    entity: CertificationEntity
    issuer: str
    cert_number: str
    certification_type: CertificationType | None
    # The program's name as the issuer writes it.
    certification_type_source: str | None
    # A two-letter US state, "FEDERAL" or "NATIONAL".
    certifying_state: str | None
    # The certifying authority, such as "STATE-TX" or "NY-NYC".
    certifying_jurisdiction: str | None
    # Coarse awarding-authority scope. Filter the list with `scope=`.
    issuer_scope: CertificationIssuerScope | None
    # The issuer's own id for the firm, as "{issuer}:{value}".
    certifier_vendor_id: str | None
    # "expired" once a real expiry date has passed, whatever the issuer's list says.
    status: CertificationStatus
    issued_at: str | None
    expires_at: str | None
    # None when there is no `expires_at`.
    expires_at_kind: CertificationDateKind | None
    # The certification ends within the request's `expiring_within_days`
    # (default 60). Always False for yearly reviews and for certifications
    # without a date.
    expiring_soon: bool
    # The expiry date has passed, or the issuer lists the certification as expired.
    expired: bool
    # The yearly paperwork is overdue; the firm is still certified.
    review_overdue: bool
    # None for every program other than DBE and ACDBE.
    dbe_reevaluation: DbeReevaluation | None
    # When the issuer's list was last read with this certification in it.
    retrieved_at: str
    classifications: list[Classification]
    # The name of the source, such as "ny_dmwbd".
    source: str
    # Only on `retrieve()`.
    request_id: str


class CertificationsListResponse(TypedDict):
    object: Literal["list"]
    request_id: str
    data: list[Certification]
    total_count: int
    has_more: bool
    limit: int
    offset: int


# ─── Bank account validation ────────────────────────────────────────────────

BankScheme = Literal["iban", "us_ach"]


class BankValidateIbanRequest(TypedDict, total=False):
    """IBAN branch of the validate request. ``scheme`` and ``iban`` required."""

    scheme: Literal["iban"]
    # Spaces, dashes and lowercase are accepted and normalized server-side.
    iban: str
    # Optional. Validated, and its country compared against the IBAN's.
    bic: str
    # Optional and NOT validated at this tier. Matching a name to an account
    # requires ownership verification, which this endpoint does not do.
    account_holder_name: str


class BankValidateUsAchRequest(TypedDict, total=False):
    """US ACH branch. ``scheme`` and ``routing_number`` required."""

    scheme: Literal["us_ach"]
    # 9-digit ABA number. Dashes and spaces accepted.
    routing_number: str
    # Optional. US account numbers carry no checksum, so nothing structural can
    # be verified — supplied only so the response can return a masked form. It
    # is never stored or logged.
    account_number: str
    account_holder_name: str


# The two schemes share nothing, so the request is a union rather than a bag of
# optional fields. The server rejects an empty object and any cross-scheme mix.
BankValidateRequest = BankValidateIbanRequest | BankValidateUsAchRequest


class BankValidationFinding(TypedDict, total=False):
    # `iban` | `bic` | `routing_number` | `iban_bic_agreement`
    field: str
    valid: bool
    # `ok` when the rule passed; otherwise the specific failure code.
    code: str
    # Safe to show a user. Never contains the value that was sent.
    message: str


class BankValidateDisplay(TypedDict, total=False):
    iban: str
    account_number: str


class BankValidateCountries(TypedDict, total=False):
    iban: str
    bic: str


# `BankSanctionsMatch` has a field named `list`, which hides the built-in there.
_Strings = list[str]


class BankSanctionsMatch(TypedDict, total=False):
    """A sanctions list entry that has the bank's BIC or its name."""

    list: str
    list_name: str
    listed_name: str
    matched_on: Literal["bic", "name"]
    programs: _Strings


BankSanctionsStatus = Literal["listed", "same_name", "not_listed", "not_checked"]


class BankSanctions(TypedDict, total=False):
    """The bank compared with the sanctions lists.

    ``listed`` means that a list has its BIC. ``same_name`` needs a person to
    compare the two, because companies share names.
    """

    status: BankSanctionsStatus
    # Safe to show a user.
    message: str
    matches: list[BankSanctionsMatch]
    checked_at: str | None


class BankListSource(TypedDict, total=False):
    """The public list that names the bank."""

    code: str
    name: str
    publisher: str
    url: str
    # Show it wherever you show the bank: some publishers require it.
    notice: str
    list_date: str


BankStatus = Literal["found", "not_found", "unknown", "unavailable"]
BankState = Literal["active", "retiring", "merged", "closed"]


class BankOfAccount(TypedDict, total=False):
    """The bank that a number belongs to, from public lists.

    It describes the bank, never the account.
    """

    # `not_found` means that the bank code isn't on a complete list of its
    # country, so it is probably wrong. `unknown` means that no list has it,
    # which alone is no warning.
    status: BankStatus
    # Safe to show a user.
    message: str
    found_by: Literal["routing_number", "iban", "bic"] | None
    name: str | None
    city: str | None
    region: str | None
    country: str | None
    bic: str | None
    lei: str | None
    state: BankState | None
    ended_on: str | None
    successor_name: str | None
    successor_code: str | None
    sanctions: BankSanctions
    source: BankListSource | None


class BankValidateResponse(TypedDict, total=False):
    """Result of a structural validation.

    ``valid`` means the details are well-formed and internally consistent, and
    NOTHING more. It is not evidence that the account exists, that it is open,
    or that it belongs to the vendor named — confirming those is account
    ownership verification, which this endpoint does not perform.

    ``disclaimer`` restates that in the payload. Surface it; do not swallow it.
    """

    valid: bool
    scheme: BankScheme
    # One entry per rule that ran. Rules are skipped, not piled up.
    findings: list[BankValidationFinding]
    # Masked display forms. Safe to store and render; the input is not.
    display: BankValidateDisplay
    # Countries derived from the input. Empty for `us_ach`.
    countries: BankValidateCountries
    # None when no number is valid. It never changes `valid`.
    bank: BankOfAccount | None
    disclaimer: str


# Richer outcome field on a lookup response. `match` is kept for backward
# compatibility; branch on `status` in new code. `pending_async` means a live
# fetch is still running, so `match` reads "not_found" and `entity` is None
# while the answer is still on its way — it is NOT a miss.
LookupStatus = Literal[
    "cache_hit",
    "sync_pulled",
    "pending_async",
    "not_found",
]

# Outcome of the SAM.gov refresh path on a lookup. `cache_fallback` is the one
# worth handling: an upstream call failed and stored data was served instead,
# with `stale` true and a `warning` explaining why.
RefreshStatus = Literal[
    "cache_hit",
    "sam_hydrated",
    "sam_refreshed",
    "sam_searched",
    "sam_not_found",
    "cache_fallback",
    "not_attempted",
]


class MatchedIdentifier(TypedDict):
    """One entry of a lookup's ``matched_identifiers``.

    An identifier you sent that the entity has, and who confirmed it.
    """

    type: IdentifierType
    # Whether an authoritative source confirmed that this ID belongs to the entity.
    verified: bool
    # Where the ID comes from, such as "sam_gov".
    source: str | None


class LookupHotPull(TypedDict, total=False):
    """Present on a lookup whose live fetch is pending or was attempted.

    On ``status == "pending_async"`` the fetch is still running and
    ``poll_url`` says where to re-check. On a terminal ``not_found`` a
    ``reason`` means the authoritative source was asked and had no record.
    """

    correlation_id: str
    poll_url: str
    reason: str


# ─── Monitors ───────────────────────────────────────────────────────────────


class Monitor(TypedDict, total=False):
    object: Literal["monitor"]
    id: str
    entity_id: str
    checks: list[CheckType]
    frequency: MonitorFrequency
    # Where change events are delivered.
    webhook_url: str
    # When the signing secret was last issued or rotated. The secret itself is
    # never returned here.
    webhook_secret_rotated_at: str | None
    status: MonitorStatus
    last_run_at: str | None
    next_run_at: str | None
    created_at: str


class MonitorWithSecret(Monitor, total=False):
    """Returned by ``monitors.create()`` and ``monitors.rotate_secret()`` only.

    ``webhook_secret`` is shown exactly once. Store it: it is the key you pass
    to ``construct_event()`` to verify this monitor's deliveries.
    """

    webhook_secret: str


class MonitorEvent(TypedDict, total=False):
    """One change a monitor detected, from ``monitors.events()``."""

    object: Literal["change_event"]
    id: str
    event_type: str
    field_path: str | None
    previous_value: Any
    new_value: Any
    detected_at: str
    verification_id: str | None
    notified: bool


# ─── Webhook payloads ───────────────────────────────────────────────────────


class WebhookChange(TypedDict, total=False):
    event_type: str
    field_path: str | None
    previous_value: Any
    new_value: Any
    detected_at: str


class MonitoringChangesDetectedData(TypedDict, total=False):
    monitor_id: str
    entity_id: str
    changes: list[WebhookChange]
    # The verification that detected the change, or None if it no longer exists.
    verification_id: str | None


class MonitoringChangesDetectedEvent(TypedDict):
    """Sent when a monitor detects a change. Each delivery carries one change."""

    event: Literal["monitoring.changes_detected"]
    created_at: str
    data: MonitoringChangesDetectedData


class VerificationCompletedResult(TypedDict, total=False):
    check_type: CheckType
    status: CheckStatus
    confidence: float | None
    provider_name: str
    origin: str | None


class VerificationCompletedData(TypedDict, total=False):
    id: str
    entity_id: str
    status: VerificationStatus
    overall_result: OverallResult | None
    completed_at: str | None
    results: list[VerificationCompletedResult]


class VerificationCompletedEvent(TypedDict):
    """Sent when a verification created with ``options.webhook_url`` completes."""

    event: Literal["verification.completed"]
    created_at: str
    data: VerificationCompletedData


WebhookEvent = MonitoringChangesDetectedEvent | VerificationCompletedEvent
