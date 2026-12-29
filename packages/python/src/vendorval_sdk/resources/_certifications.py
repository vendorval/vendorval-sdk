"""Certifications resource (sync + async).

Today this surface is read-only — `list` + `retrieve`. POST + DELETE
(manual upload + revoke) land in a follow-up SDK release once those
API routes ship.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

import httpx

from .._models import Response
from .._request import ResolvedConfig, execute_async, execute_sync, prepare


def _joined(value: str | list[str] | None) -> str | None:
    return ",".join(value) if isinstance(value, list) else value


def _build_query(
    *,
    entity_id: str | None,
    tin: str | None,
    uei: str | None,
    duns: str | None,
    cage: str | None,
    lei: str | None,
    vat_id: str | None,
    state_entity_id: str | None,
    diversity_cert_id: str | None,
    contractor_license_id: str | None,
    medicaid_provider_id: str | None,
    wcb_employer_number: str | None,
    npi: str | None,
    name: str | None,
    issuer: str | None,
    status: str | None,
    category: str | None,
    certification_type: str | list[str] | None,
    entity_state: str | None,
    certifying_state: str | list[str] | None,
    certifying_jurisdiction: str | list[str] | None,
    scope: str | list[str] | None,
    expiring_within_days: int | None,
    limit: int | None,
    offset: int | None,
) -> dict[str, Any]:
    """Build the GET query payload.

    Identifier params (tin / uei / duns / lei / vat_id / state_entity_id /
    npi) are resolved server-side via the same path `/v1/entities/lookup`
    uses. Saves callers a 2-step lookup-then-query flow. Passing multiple
    identifiers that resolve to different entities → 400.

    `certification_type`, `certifying_state`, `certifying_jurisdiction` and
    `scope` take a single value or a list (OR).
    """
    return {
        "entity_id": entity_id,
        "tin": tin,
        "uei": uei,
        "duns": duns,
        "cage": cage,
        "lei": lei,
        "vat_id": vat_id,
        "state_entity_id": state_entity_id,
        "diversity_cert_id": diversity_cert_id,
        "contractor_license_id": contractor_license_id,
        "medicaid_provider_id": medicaid_provider_id,
        "wcb_employer_number": wcb_employer_number,
        "npi": npi,
        "name": name,
        "issuer": issuer,
        "status": status,
        "category": category,
        "certification_type": _joined(certification_type),
        "entity_state": entity_state,
        "certifying_state": _joined(certifying_state),
        "certifying_jurisdiction": _joined(certifying_jurisdiction),
        "scope": _joined(scope),
        "expiring_within_days": expiring_within_days,
        "limit": limit,
        "offset": offset,
    }


class CertificationsResource:
    def __init__(self, cfg: ResolvedConfig, client: httpx.Client) -> None:
        self._cfg = cfg
        self._client = client

    def list(
        self,
        *,
        entity_id: str | None = None,
        tin: str | None = None,
        uei: str | None = None,
        duns: str | None = None,
        cage: str | None = None,
        lei: str | None = None,
        vat_id: str | None = None,
        state_entity_id: str | None = None,
        diversity_cert_id: str | None = None,
        contractor_license_id: str | None = None,
        medicaid_provider_id: str | None = None,
        wcb_employer_number: str | None = None,
        npi: str | None = None,
        name: str | None = None,
        issuer: str | None = None,
        status: str | None = None,
        category: str | None = None,
        certification_type: str | list[str] | None = None,
        entity_state: str | None = None,
        certifying_state: str | list[str] | None = None,
        certifying_jurisdiction: str | list[str] | None = None,
        scope: str | list[str] | None = None,
        expiring_within_days: int | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> Response:
        """List certifications for the calling org.

        Returns the full list envelope verbatim so callers see pagination
        metadata (`total_count`, `has_more`, `limit`, `offset`) without
        re-querying for the count. Access rows via `response["data"]`,
        or call `response.to_dict()` to work with the full payload as a
        plain dictionary.

        Identifier params (`tin`, `uei`, `duns`, `cage`, `lei`,
        `vat_id`, `state_entity_id`, `npi`, …) scope to the entity that matches the
        identifier — server normalizes + hashes + joins the same way
        `/v1/entities/lookup` does. Saves a 2-step lookup-then-query flow.
        `name` finds the best-matching companies instead, and is ignored
        when one of the others is given.

        `entity_state` is the state of the firm's address;
        `certifying_state` and `certifying_jurisdiction` say who certified it
        (such as `"NY"` or `"FEDERAL"`, and `"STATE-TX"` or `"NY-NYC"`).
        """
        prepared = prepare(
            self._cfg,
            method="GET",
            path="/v1/certifications",
            query=_build_query(
                entity_id=entity_id,
                tin=tin,
                uei=uei,
                duns=duns,
                cage=cage,
                lei=lei,
                vat_id=vat_id,
                state_entity_id=state_entity_id,
                diversity_cert_id=diversity_cert_id,
                contractor_license_id=contractor_license_id,
                medicaid_provider_id=medicaid_provider_id,
                wcb_employer_number=wcb_employer_number,
                npi=npi,
                name=name,
                issuer=issuer,
                status=status,
                category=category,
                certification_type=certification_type,
                entity_state=entity_state,
                certifying_state=certifying_state,
                certifying_jurisdiction=certifying_jurisdiction,
                scope=scope,
                expiring_within_days=expiring_within_days,
                limit=limit,
                offset=offset,
            ),
        )
        res = execute_sync(self._client, prepared)
        return Response(res.data, res.request_id, res.status)

    def retrieve(self, certification_id: str) -> Response:
        """Fetch a single certification by its public id (`cert_…`)."""
        prepared = prepare(
            self._cfg,
            method="GET",
            path=f"/v1/certifications/{quote(certification_id, safe='')}",
        )
        res = execute_sync(self._client, prepared)
        return Response(res.data, res.request_id, res.status)


class AsyncCertificationsResource:
    def __init__(self, cfg: ResolvedConfig, client: httpx.AsyncClient) -> None:
        self._cfg = cfg
        self._client = client

    async def list(
        self,
        *,
        entity_id: str | None = None,
        tin: str | None = None,
        uei: str | None = None,
        duns: str | None = None,
        cage: str | None = None,
        lei: str | None = None,
        vat_id: str | None = None,
        state_entity_id: str | None = None,
        diversity_cert_id: str | None = None,
        contractor_license_id: str | None = None,
        medicaid_provider_id: str | None = None,
        wcb_employer_number: str | None = None,
        npi: str | None = None,
        name: str | None = None,
        issuer: str | None = None,
        status: str | None = None,
        category: str | None = None,
        certification_type: str | list[str] | None = None,
        entity_state: str | None = None,
        certifying_state: str | list[str] | None = None,
        certifying_jurisdiction: str | list[str] | None = None,
        scope: str | list[str] | None = None,
        expiring_within_days: int | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> Response:
        prepared = prepare(
            self._cfg,
            method="GET",
            path="/v1/certifications",
            query=_build_query(
                entity_id=entity_id,
                tin=tin,
                uei=uei,
                duns=duns,
                cage=cage,
                lei=lei,
                vat_id=vat_id,
                state_entity_id=state_entity_id,
                diversity_cert_id=diversity_cert_id,
                contractor_license_id=contractor_license_id,
                medicaid_provider_id=medicaid_provider_id,
                wcb_employer_number=wcb_employer_number,
                npi=npi,
                name=name,
                issuer=issuer,
                status=status,
                category=category,
                certification_type=certification_type,
                entity_state=entity_state,
                certifying_state=certifying_state,
                certifying_jurisdiction=certifying_jurisdiction,
                scope=scope,
                expiring_within_days=expiring_within_days,
                limit=limit,
                offset=offset,
            ),
        )
        res = await execute_async(self._client, prepared)
        return Response(res.data, res.request_id, res.status)

    async def retrieve(self, certification_id: str) -> Response:
        prepared = prepare(
            self._cfg,
            method="GET",
            path=f"/v1/certifications/{quote(certification_id, safe='')}",
        )
        res = await execute_async(self._client, prepared)
        return Response(res.data, res.request_id, res.status)
