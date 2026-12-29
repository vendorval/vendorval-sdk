"""An answer about a vendor that isn't on file has results, and nothing stored."""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest
import respx

from vendorval_sdk import AsyncVendorval, Vendorval

UNSTORED: dict[str, Any] = {
    "object": "verification_bundle",
    "livemode": True,
    "entity": None,
    "entity_created": False,
    "not_created_reason": "not_authoritatively_confirmed",
    "checks": [
        {
            "check_type": "restricted_party_screening",
            "status": "pass",
            "confidence": 0.9,
            "explanation": "Not named on any of 11 lists.",
            "provider_name": "restricted_parties",
            "origin": "cached",
        }
    ],
}


def _answer() -> respx.Route:
    return respx.post("https://api.example/v1/verify").mock(return_value=httpx.Response(200, json=UNSTORED))


@respx.mock
def test_create_and_wait_returns_it_at_once() -> None:
    route = _answer()
    with Vendorval(api_key="vv_test_x", base_url="https://api.example") as client:
        bundle = client.verifications.create_and_wait(
            legal_name="Example Drone Company", checks=["restricted_party_screening"]
        )
    assert route.call_count == 1
    sent = json.loads(route.calls[0].request.content)
    assert sent["legal_name"] == "Example Drone Company"
    assert "identifiers" not in sent
    assert bundle.checks[0]["status"] == "pass"
    assert bundle.verification.to_dict() == {}


@pytest.mark.asyncio
@respx.mock
async def test_async_create_and_wait_returns_it_at_once() -> None:
    route = _answer()
    async with AsyncVendorval(api_key="vv_test_x", base_url="https://api.example") as client:
        bundle = await client.verifications.create_and_wait(
            legal_name="Example Drone Company", checks=["restricted_party_screening"]
        )
    assert route.call_count == 1
    assert bundle.not_created_reason == "not_authoritatively_confirmed"
