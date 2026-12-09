# chudmax-web — the web chart (Strata with the in-process mock engine)

This repo publishes BOTH artifacts: the chart as an OCI artifact
(`ghcr.io/urmanac/chudmax-web`) and the web image (`ghcr.io/urmanac/chudmax/web`)
— on a `v<semver>` tag, CI builds the amd64+arm64 manifest list, pushes both
and cosign-signs them keylessly under the workflow identity. Until the first
tag lands, build/load yourself (web-image/README.md). The chart moved here
from the `urmanac/chudmax-mcp` workbench at the phase-10 publishing milestone
(spec: helix-specs `design/tasks/000901_chudmax-k8s-phase-10/`); the umbrella
chart's `web` dependency now resolves the published reference.

The ChudMax web is **Strata** (the public fork, `github.com/kingdonb/Strata`)
running `python -m serve.server --engine mock`: one workload whose in-process
scripted MockEngine answers chat while `/health`, `/mcp` and
`/v1/chat/completions` are real endpoints — the card's "web chart with the
mock engine", literally. The image is built from the **public** Strata at a
pinned SHA (the umbrella's README records it); phase 7's Flagger canary reuses
the same image, nothing thrown away.

## Values

| Value | Default | Meaning |
|---|---|---|
| `image` | `ghcr.io/urmanac/chudmax/web:0.1.1` | Published by this repo's CI on a `v<semver>` tag (multi-arch, cosign-signed) — until then build/load it yourself (`web-image/README.md`; `pullPolicy: IfNotPresent` uses the loaded image). |
| `engineMode` | `mock` | `--engine mock` (the in-process scripted engine). The real-engine attach is the phase-15 route decision — a knob, not wiring. |
| `port` | `8080` | The serving port. |
| `allowedHosts` | `auto` | Strata's DNS-rebinding guard: `"auto"` renders this release's Service DNS names + `localhost,127.0.0.1`; a list is used verbatim; `"*"` disables the check (available, discouraged). |
| `probe.path` | `/health` | The readiness/liveness probe path. |
| `extraEnv` / `extraArgs` | `[]` | Passthroughs — e.g. `--mcp-config` for a user-mounted config. |
| `automountServiceAccountToken` | `false` | Pod-level (the web needs no API access). |

## The guard (STRATA_ALLOWED_HOSTS)

Without an API key, Strata's `parse_request` passes **every** request through
the Host check first — an unknown Host gets a **403** telling the caller to add
the name. The `auto` default renders exactly what in-cluster callers and
port-forwards send (the Service DNS names + loopback), so `helm test` (whose
curl sends the Service DNS name as Host) doubles as the guard's proof.

## Deviations, on purpose

- **No bundled mock engine workload** — the mock engine IS this workload
  (Strata's `--engine mock`); there is no separate fake server to deploy.
- **No NetworkPolicies** — CNI-dependent egress rules were the phase-4b F5
  trap; the web's constraints wait for the phase-15 route and the phase-12 CNI
  inventory. Policies arrive with placement (phases 12/15).
- **No engine-URL wiring** — the web runs its own in-process engine; pointing
  it at the engine Service is the phase-15 route decision.

## Phase 7 example (not wired here): the tickets-mcp McpHub config

    # a ConfigMap mounting mcp-config.json:
    # {"mcpServers": {"chudmax-tickets": {"url": "http://<mcp-service>.<ns>.svc:8080/mcp"}}}
    extraArgs: ["--mcp-config", "/etc/mcp/mcp-config.json"]

Then `GET /mcp` reports the tickets server's tools — the canary's tool-count
check.

## License

The chart, the image build recipe and everything else in this repo are licensed
under the [Apache License 2.0](LICENSE) — Copyright 2026 The Urmanac Authors
([NOTICE](NOTICE)).

The web image is built from Strata, which is MIT-licensed, and redistributes
it together with the works Strata's tree holds (KaTeX, the Outfit fonts, code
taken from other projects, files derived from models) and the Python packages
it installs. Not all of that is MIT. What is known about it is in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), which is an inventory, not a
guarantee of completeness.

From version 0.1.1 on, the image carries Strata's license at `/app/LICENSE`
and the `org.opencontainers.image.licenses` label, and leaves out one
directory of Strata's tree (a model-derived control vector under the model's
own license). The 0.1.0 image was built before these changes: it has neither
the license file nor the label, and it includes that directory.
