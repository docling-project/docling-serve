# docling-serve

This file gives guidance to AI coding agents that work in this repository.

## Communication

Use ASD-STE100 Simplified Technical English when you communicate with the user.
Use short sentences, active voice, and consistent terms. Keep code identifiers,
API names, and quoted source text exact. State the result and any limits clearly.

## Project overview

docling-serve is a FastAPI service and CLI that runs Docling conversions over HTTP.
It uses docling-jobkit for conversion management and job engines (local, RQ, Ray),
and the service data models in `docling.datamodel.service` from Docling.

## Where a change belongs

Check this table before you write code. Many PRs are closed because the change
belongs in another repository.

| Change | Repository |
| --- | --- |
| Conversion result, parsing, backends, models | docling |
| Export and serialization (Markdown, text, HTML, chunk text), `DoclingDocument` | docling-core |
| Request options, task status values, response models, WebSocket messages | docling (`docling/datamodel/service`) and the docling client |
| Converter manager, preset registries, local/RQ/Ray engines, connectors, source fetch, result packaging | docling-jobkit |
| Endpoints, settings and env parsing, auth, policy checks, capabilities, UI, container images, metrics, tracing | docling-serve |

- Do not subclass or widen a Docling service model in this repository. Do not add
  `type: ignore` to work around a missing upstream value. Change the model upstream.
- For a change across repositories, the order is docling, then docling-jobkit, then
  docling-serve. Open the serve PR after the upstream releases. Raise the lower bounds
  in `pyproject.toml`. Do not use `hasattr`, `getattr`, or skip markers to support an
  unreleased upstream API.

## Before you start

- Reproduce the problem on the current `main`. If you cannot reproduce it, say so.
- Search open and recently merged PRs and issues for the same problem.
- For a new feature, an issue must exist and a maintainer must agree to the design.

## Project structure

```text
docling_serve/app.py               # FastAPI app and endpoints
docling_serve/settings.py          # DoclingServeSettings, env parsing
docling_serve/policy.py            # allowlist checks on requests (build_service_policy, validate_convert_options)
docling_serve/capabilities.py      # capabilities document (_STAGES)
docling_serve/orchestrator_factory.py  # _build_cm_config(), engine setup
docling_serve/__main__.py          # CLI, rq_worker()
docling_serve/auth.py              # APIKeyAuth
docling_serve/public_errors.py     # errors that clients see
ui/                                # web UI (built with `make ui`)
docs/                              # user docs; docs/usage.md is generated
tests/                             # pytest suite
```

## Key commands

```bash
uv sync --frozen --all-extras --no-extra flash-attn  # install the dev environment
make check                            # read-only: ruff, ty, lock
make fix                              # ruff format and auto-fixes
uv run prek run --all-files           # all hooks, also regenerates docs/usage.md
uv run pytest tests/<file>.py         # targeted tests
uv run scripts/update_doc_usage.py    # regenerate docs/usage.md
make md-lint                          # lint Markdown (needs a container runtime)
make ui                               # build the UI bundle
```

## Add or change a setting

1. Add the field to `DoclingServeSettings` with a safe default. Add list and dict
   fields to the matching parsing validator, so the env forms work.
2. Pass the value in **both** config builders: `_build_cm_config()` and `rq_worker()`.
3. For a model stage, add an entry to `_STAGES` in `capabilities.py`.
4. Add a row to `docs/configuration.md`. Regenerate `docs/usage.md`.
5. Add a test that proves the setting has an effect, not only that it parses.

A new model stage uses the preset scheme: `default_<stage>_preset`,
`allowed_<stage>_presets`, `custom_<stage>_presets`, and
`allow_custom_<stage>_config` (default `False`).

## Security: requests are not trusted

Read the threat model in `.github/SECURITY.md`. Documents follow the Docling threat model.

- Each new endpoint requires the API key through `Depends(require_auth)`. Management
  and diagnostic endpoints are included. Only the health, version, capabilities, and
  documentation pages are open. Add the endpoint to the auth tests.
- A task ID is a capability. Do not add an endpoint that lists or enumerates tasks
  or results unless a setting enables it, the default is off, and the docs explain the risk.
  The tenant header is not an authentication boundary.
- Run policy checks in docling-serve, before the task is enqueued. Apply them to every
  path: sync, async, file, source, chunk, batch, and WebSocket. Resolve an omitted value
  to the configured default before you check the allowlist.
- A URL that the client chooses (source, callback, `put` target, preset endpoint) must
  obey the existing private-address check or a setting that is off by default. Do not
  send configured headers or credentials to a host that the client chooses.
- Do not accept a server file path from a request field, also not inside connector
  configuration, unless the operator configures an allowed root. Resolve the path and
  check that it stays inside that root.
- Apply size and count limits before you read the body into memory. Apply them to
  every endpoint family.
- Do not log the API key, auth headers, presigned URLs, or storage credentials.
  Check the edge cases of header propagation, such as an empty prefix.
- Return errors through `public_errors`. Do not return stack traces or server paths.
- A new option defaults to the safe value. Add a test with a hostile request for
  each guard. The test must fail without the guard.
- Do not report a vulnerability in a public issue or PR. Use private vulnerability
  reporting. Do not describe an unpublished advisory in a commit message.

## Code standards

Follow the code standards in Docling's `AGENTS.md`: typed public APIs, Pydantic models
for contracts, `pathlib`, no attribute probing, no trivial or mock-heavy tests. Also:

- Keep form and JSON request parity. Keep sync and async endpoint parity.
- Keep behavior the same on the local, RQ, and Ray engines.
- Containerfile: do not pin a floating base tag to a patch version. CI pulls fresh images.
  In shell, `VAR=x cmd1 && cmd2` sets `VAR` only for `cmd1`. Reproduce a build failure
  before you change the build.

## Pull requests

- Title in Conventional Commits format (Mergify enforces it). Sign off each commit (`git commit -s`).
- One concern per PR.
- In the PR description, state: behavior before and after, whether you reproduced the
  problem on `main`, why the change belongs in this repository, the guard and test for
  any security-relevant change, the commands you ran with results, and the checks not run.

## Before finishing

Run `make check` and the tests for the files and behavior you changed. If you changed
settings or docs, regenerate `docs/usage.md` and run `make md-lint`. Do not describe a
skipped or failed check as passed.
