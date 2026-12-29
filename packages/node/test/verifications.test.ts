import { describe, expect, it, vi } from "vitest";

import { Vendorval, type VerificationBundle } from "../src/index.js";

/** What the API answers when no vendor on file matches: results, and nothing stored. */
const UNSTORED = {
  object: "verification_bundle",
  livemode: true,
  entity: null,
  entity_created: false,
  not_created_reason: "not_authoritatively_confirmed",
  checks: [
    {
      check_type: "restricted_party_screening",
      status: "pass",
      confidence: 0.9,
      explanation: "Not named on any of 11 lists.",
      provider_name: "restricted_parties",
      origin: "cached",
    },
  ],
};

function clientAnswering(body: unknown) {
  const fetch = vi.fn(async (_url: string, _init: RequestInit) =>
    new Response(JSON.stringify(body), { status: 200, headers: { "content-type": "application/json" } }),
  );
  return { fetch, client: new Vendorval({ apiKey: "vv_test_x", baseUrl: "https://api.example", fetch: fetch as never }) };
}

describe("an answer about a vendor that isn't on file", () => {
  it("screens a name without identifiers", async () => {
    const { client, fetch } = clientAnswering(UNSTORED);
    await client.verifications.create({ legal_name: "Example Drone Company", checks: ["restricted_party_screening"] });
    const sent = JSON.parse(fetch.mock.calls[0]![1].body as string);
    expect(sent).toMatchObject({ legal_name: "Example Drone Company", checks: ["restricted_party_screening"] });
    expect(sent).not.toHaveProperty("identifiers");
  });

  it("is returned by createAndWait at once, because there is nothing to wait for", async () => {
    const { client, fetch } = clientAnswering(UNSTORED);
    const bundle: VerificationBundle = await client.verifications.createAndWait({
      legal_name: "Example Drone Company",
      checks: ["restricted_party_screening"],
    });
    expect(fetch).toHaveBeenCalledTimes(1);
    // The type tells the two answers apart.
    if (bundle.verification) throw new Error("expected no stored verification");
    expect(bundle.checks[0]?.status).toBe("pass");
    expect(bundle.not_created_reason).toBe("not_authoritatively_confirmed");
  });
});
