# AGENTS.md

## What this repo is

`vendorval-sdk` is the home of VendorVal's official, open-source client libraries:

- **Node / TypeScript** — `packages/node`, published to npm as [`vendorval-sdk`](https://www.npmjs.com/package/vendorval-sdk).
- **Python** — `packages/python`, published to PyPI as [`vendorval-sdk`](https://pypi.org/project/vendorval-sdk/).

Both wrap the [VendorVal REST API](https://docs.vendorval.com) (`https://api.vendorval.com/v1`) and expose the same surface so the two languages stay at parity. VendorVal is a vendor-verification product by VendorVal LLC; `specs/openapi.json` is a snapshot of the VendorVal API's OpenAPI spec, mirrored from the API's public `/v1/openapi.json` endpoint.

> **This repository is public.** Treat everything here as world-readable. Do not commit secrets, production or customer data, internal hostnames, internal issue/PR numbers, internal infrastructure details, or internal-only tooling. Write changelog entries and code comments for SDK consumers, not for an internal audience.

## Layout

```
packages/node/      TypeScript SDK (npm)
packages/python/    Python SDK (PyPI)
examples/           Runnable per-language examples
specs/openapi.json  Snapshot of the API spec (generated — do not hand-edit)
scripts/            Spec-sync + type-parity helpers
```

## Working on the Node SDK

Requires Node >=20 and pnpm 10; CI covers Node 20, 22, and 24.

```bash
pnpm install
pnpm -r build      # bundle with tsup (ESM + CJS + .d.ts)
pnpm -r test       # vitest
pnpm --filter vendorval-sdk typecheck
pnpm --filter vendorval-sdk lint   # eslint
pnpm --filter vendorval-sdk exec vitest run test/retry.test.ts -t "test name"   # one test
```

## Working on the Python SDK

Requires Python >=3.11 and uv; CI covers Python 3.11–3.14.

```bash
cd packages/python
uv sync
uv run pytest
uv run pytest tests/test_retry.py -k "name"   # one test
uv run ruff check src tests
uv run mypy src
```

## Conventions

- **Contract tests hold both SDKs to the spec.** `packages/node/test/contract.test.ts` and `packages/python/tests/test_contract.py` check every request and enum against `specs/openapi.json`. After a spec refresh, a failure there means the SDK has to follow the API.
- **`API_VERSION` is separate from `VERSION`.** It is sent as `Accept-Version` and pins the response shapes. Bump it only on purpose, in both SDKs together with the types (see [`RELEASING.md`](./RELEASING.md)).
- **Keep the two SDKs at parity.** A public type or method added on one side should have an equivalent on the other; `scripts/check-type-parity.mjs` (and the `type-parity` workflow) guards this. A type that exists on one side on purpose goes in that script's allowlist, with a reason.
- **Don't hand-edit `specs/openapi.json`.** Run `node scripts/sync-openapi.mjs` to refresh it from the API's public spec.
- **Conventional commits** (`feat:`, `fix:`, `docs:`, `chore:`, …). Each package keeps its own `CHANGELOG.md`; the root `CHANGELOG.md` is an aggregate index.
- **Releases** are tag-driven and publish via OIDC trusted publishing — see [`RELEASING.md`](./RELEASING.md). Bump the runtime `VERSION` constant (`packages/node/src/version.ts`, `packages/python/src/vendorval_sdk/_version.py`) alongside the package manifest.

## Security

Never commit credentials. A local `.env` (used for live smoke tests) is gitignored and must stay that way; its values are for local use only. Publishing uses OIDC, so no registry tokens belong in the repository.

## Agent workflow

Read nearby code and existing patterns before changing anything. Prefer small, reviewable diffs. Run the most relevant build/test/lint commands after changes. Explain what changed and what you did not test.

## Do not

- Add dependencies without checking existing manifests first
- Large refactors unless requested
- Invent architecture facts — verify in code or mark "verify before use"

## Issue tracking

Use this repository's public GitHub issues for SDK bugs and features. Keep internal planning and private infrastructure references out of public documentation.
