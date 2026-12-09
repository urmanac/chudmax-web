# The ChudMax web image (Strata)

Phase 6's image for the web chart. Strata ships no Dockerfile, so this
directory carries one: `python:3.12-slim`, the runtime wheels from
`terminal/requirements.txt` (no build tools — nothing compiles), non-root uid
65532, `ENTRYPOINT python -m serve.server`.

## The pin

| What | Value |
|---|---|
| Source | `github.com/kingdonb/Strata` (public, MIT) |
| Pinned SHA | `de34ebaa521d8f628b4bb1884e5c34101730299a` |
| Tag at the pin | `v0.2.21-mbp.rtx.1` |

A moving `main` never silently changes the image: this repo's CI fetches this
exact SHA at build time. Bump the pin by editing the table here (the chart
values and consumers reference the image, not the SHA). After the phase-10
flip the kind rehearsals pull the published image from ghcr.io; this checkout
is the build source CI uses.

## Build and load

    git fetch --depth 1 https://github.com/kingdonb/Strata de34ebaa521d8f628b4bb1884e5c34101730299a
    podman build -t ghcr.io/urmanac/chudmax/web:0.1.1 -f web-image/Dockerfile <strata-checkout>
    podman save --format docker-archive -o web.tar ghcr.io/urmanac/chudmax/web:0.1.1
    kind load image-archive web.tar

The image is tagged with the chart's default reference, so
`pullPolicy: IfNotPresent` uses the loaded image and no registry is touched.
Phase 7's Flagger canary reuses the same image and pin — nothing thrown away.

## Arches

Both arches build in CI (the arm64 leg under qemu binfmt — this is the first
non-COPY-only image in the effort; a pip install cannot cross-compile). The
sandbox builds amd64 only (binfmt denied there) and records it honestly.
Every runtime dependency ships aarch64 wheels — verify on any pin bump.

## Licenses

The Dockerfile is Apache-2.0, like the rest of this repo, but nothing from this
repo is copied into the image. From version 0.1.1 on:

- The image is labelled `org.opencontainers.image.licenses="MIT"`, the license
  of its principal content, Strata. The label is not a full account: the image
  also holds works under other licenses, listed as far as they are known in
  `../THIRD_PARTY_NOTICES.md`.
- The image carries Strata's license at `/app/LICENSE` (the Dockerfile copies
  it from the root of the Strata checkout, because it sits outside
  `terminal/`).
- The image leaves out `terminal/data/experimental-speed-projection/`. Strata's
  README in that directory says the control vector there was made from a
  model's activations and that the model's license (Qwen Community License
  1.0) applies to it. The mock engine does not load it. The Dockerfile's first
  stage removes it, so it is in no layer of the final image.

The 0.1.0 image was built before these changes: no license file, no label, and
the directory above is in it.

On a pin bump, check that `../THIRD_PARTY_NOTICES.md` still matches Strata's
`terminal/` and `requirements.txt`, and look for new files whose license is
not Strata's own.
