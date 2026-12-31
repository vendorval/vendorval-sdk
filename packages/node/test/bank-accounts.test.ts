import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ValidationError, Vendorval } from "../src/index.js";
import type { BankOfAccount, BankValidateResponse } from "../src/index.js";

/**
 * Covers the request the SDK sends and the shape it hands back. The API's own
 * validation rules are tested server-side; what matters here is that the
 * client builds a body the API accepts and does not mangle the response.
 */

const DISCLAIMER =
  "Structural validation only. This confirms the details are well-formed and " +
  "internally consistent. It does not confirm the account exists, and it does " +
  "not confirm the account belongs to this vendor. Do not treat it as approval to pay.";

function okResponse(overrides: Partial<BankValidateResponse> = {}): BankValidateResponse {
  return {
    valid: true,
    scheme: "iban",
    findings: [{ field: "iban", valid: true, code: "ok", message: "Well-formed." }],
    display: { iban: "DE89••••••••••••••3000" },
    countries: { iban: "DE" },
    bank: null,
    disclaimer: DISCLAIMER,
    ...overrides,
  };
}

let calls: Array<{ url: string; init: RequestInit }> = [];
const originalFetch = globalThis.fetch;

function stubFetch(body: unknown, status = 200): void {
  globalThis.fetch = (async (input: RequestInfo | URL, init: RequestInit = {}) => {
    calls.push({ url: input.toString(), init });
    return new Response(JSON.stringify(body), {
      status,
      headers: { "content-type": "application/json", "x-request-id": "req_test" },
    });
  }) as typeof globalThis.fetch;
}

/**
 * The single captured request, asserting there was exactly one. Returns a
 * non-optional value so the tests read cleanly under
 * `noUncheckedIndexedAccess`, and fails loudly if no call was made — which
 * would otherwise show up as a confusing undefined dereference.
 */
function onlyCall(): { url: string; init: RequestInit } {
  if (calls.length !== 1) {
    throw new Error(`expected exactly 1 request, saw ${calls.length}`);
  }
  return calls[0] as { url: string; init: RequestInit };
}

function sentBody(): Record<string, unknown> {
  return JSON.parse(String(onlyCall().init.body)) as Record<string, unknown>;
}

function client(): Vendorval {
  return new Vendorval({ apiKey: "vv_test_key", baseUrl: "https://api.example.test/v1" });
}

beforeEach(() => {
  calls = [];
});

afterEach(() => {
  globalThis.fetch = originalFetch;
  vi.restoreAllMocks();
});

describe("bankAccounts.validate — request", () => {
  it("POSTs to the validate path with the IBAN body", async () => {
    stubFetch(okResponse());
    await client().bankAccounts.validate({
      scheme: "iban",
      iban: "DE89 3704 0044 0532 0130 00",
    });

    expect(onlyCall().url).toContain("/v1/bank-accounts/validate");
    expect(onlyCall().init.method).toBe("POST");
    expect(sentBody()).toEqual({
      scheme: "iban",
      iban: "DE89 3704 0044 0532 0130 00",
    });
  });

  it("passes a BIC through when supplied", async () => {
    stubFetch(okResponse());
    await client().bankAccounts.validate({
      scheme: "iban",
      iban: "DE89370400440532013000",
      bic: "DEUTDEFF",
    });
    expect(sentBody()).toEqual({
      scheme: "iban",
      iban: "DE89370400440532013000",
      bic: "DEUTDEFF",
    });
  });

  it("omits optional fields that are present but empty", async () => {
    // Regression pin for the asymmetry CodeRabbit caught: Node forwarded the
    // request unchanged, so bic: "" was sent and the API rejected the WHOLE
    // request for a field the caller had simply left blank. Python already
    // stripped these.
    stubFetch(okResponse());
    await client().bankAccounts.validate({
      scheme: "iban",
      iban: "DE89370400440532013000",
      bic: "",
      account_holder_name: "   ",
    });
    const body = sentBody();
    expect(body).toEqual({ scheme: "iban", iban: "DE89370400440532013000" });
    expect(Object.keys(body)).not.toContain("bic");
    expect(Object.keys(body)).not.toContain("account_holder_name");
  });

  it("omits an empty us_ach account number", async () => {
    stubFetch(okResponse({ scheme: "us_ach", display: {}, countries: {} }));
    await client().bankAccounts.validate({
      scheme: "us_ach",
      routing_number: "021000021",
      account_number: "",
    });
    expect(sentBody()).toEqual({ scheme: "us_ach", routing_number: "021000021" });
  });

  it("does NOT strip a required field, even when empty", async () => {
    // An empty `iban` must still reach the API and still fail there. Silently
    // dropping it would turn a caller mistake into a confusing schema error.
    stubFetch(okResponse());
    await client().bankAccounts.validate({ scheme: "iban", iban: "" });
    expect(sentBody()).toEqual({ scheme: "iban", iban: "" });
  });

  it("sends the us_ach body without any IBAN field", async () => {
    stubFetch(okResponse({ scheme: "us_ach", display: {}, countries: {} }));
    await client().bankAccounts.validate({
      scheme: "us_ach",
      routing_number: "021000021",
      account_number: "123456789",
    });
    const body = sentBody();
    expect(body).toEqual({
      scheme: "us_ach",
      routing_number: "021000021",
      account_number: "123456789",
    });
    expect(Object.keys(body)).not.toContain("iban");
  });
});

describe("bankAccounts.validate — response", () => {
  it("returns the body plus a request id", async () => {
    stubFetch(okResponse());
    const res = await client().bankAccounts.validate({
      scheme: "iban",
      iban: "DE89370400440532013000",
    });
    expect(res.valid).toBe(true);
    expect(res.scheme).toBe("iban");
    expect(res.display.iban).toBe("DE89••••••••••••••3000");
    expect(res._requestId).toBe("req_test");
  });

  it("does NOT throw on a structurally invalid account — that is a 200", async () => {
    // The distinction the API contract rests on. A thrown error must mean the
    // request was malformed, never that the account was bad.
    stubFetch(
      okResponse({
        valid: false,
        findings: [
          {
            field: "iban",
            valid: false,
            code: "bad_check_digits",
            message: "The check digits do not match the rest of the IBAN.",
          },
        ],
      }),
    );
    const res = await client().bankAccounts.validate({
      scheme: "iban",
      iban: "DE89370400440532013001",
    });
    expect(res.valid).toBe(false);
    expect(res.findings.map((f) => f.code)).toEqual(["bad_check_digits"]);
  });

  it("preserves every finding, including a cross-border mismatch", async () => {
    stubFetch(
      okResponse({
        valid: false,
        countries: { iban: "DE", bic: "NL" },
        findings: [
          { field: "iban", valid: true, code: "ok", message: "Well-formed." },
          { field: "bic", valid: true, code: "ok", message: "Well-formed." },
          {
            field: "iban_bic_agreement",
            valid: false,
            code: "country_mismatch",
            message: "The IBAN is a DE account but the BIC is registered in NL.",
          },
        ],
      }),
    );
    const res = await client().bankAccounts.validate({
      scheme: "iban",
      iban: "DE89370400440532013000",
      bic: "ABNANL2A",
    });
    expect(res.findings).toHaveLength(3);
    expect(res.findings.filter((f) => !f.valid).map((f) => f.code)).toEqual([
      "country_mismatch",
    ]);
  });

  it("carries the disclaimer through unmodified", async () => {
    // Consumers are told to surface this. If the SDK dropped or truncated it,
    // the caveat would silently stop reaching whoever sees the result.
    stubFetch(okResponse());
    const res = await client().bankAccounts.validate({
      scheme: "iban",
      iban: "DE89370400440532013000",
    });
    expect(res.disclaimer).toBe(DISCLAIMER);
    expect(res.disclaimer).toContain("does not confirm the account exists");
    expect(res.disclaimer).toContain("approval to pay");
  });

  it("hands back the bank, with the notice that has to be shown", async () => {
    const bank: BankOfAccount = {
      status: "found",
      message: "The bank code in this IBAN belongs to Example Bank in Berlin.",
      found_by: "iban",
      name: "Example Bank",
      city: "Berlin",
      region: null,
      country: "DE",
      bic: "EXAMDEFFXXX",
      lei: null,
      state: "active",
      ended_on: null,
      successor_name: null,
      successor_code: null,
      sanctions: {
        status: "listed",
        message: "The BIC EXAMDEFF is on a sanctions list.",
        matches: [
          { list: "example", list_name: "Example list", listed_name: "EXAMPLE BANK", matched_on: "bic", programs: ["EX"] },
        ],
        checked_at: "2026-12-31T06:00:00.000Z",
      },
      source: {
        code: "example",
        name: "Example bank codes",
        publisher: "Example Central Bank",
        url: "https://example.com",
        notice: "Source: Example Central Bank",
        list_date: "2026-12-07",
      },
    };
    stubFetch(okResponse({ bank }));
    const res = await client().bankAccounts.validate({ scheme: "iban", iban: "DE89370400440532013000" });
    expect(res.bank).toEqual(bank);
    // A listed bank doesn't make the number wrong.
    expect(res.valid).toBe(true);
  });

  it("throws when the REQUEST is rejected", async () => {
    stubFetch({ error: { code: "validation_error", message: "scheme is required" } }, 422);
    // The specific class, not just "something threw" — a bare toThrow() would
    // also pass on a request-construction or parse error.
    await expect(
      client().bankAccounts.validate({ scheme: "iban", iban: "" }),
    ).rejects.toBeInstanceOf(ValidationError);
  });
});

describe("the resource is reachable from the client", () => {
  it("is exposed as client.bankAccounts", () => {
    const c = client();
    expect(c.bankAccounts).toBeDefined();
    expect(typeof c.bankAccounts.validate).toBe("function");
  });
});
