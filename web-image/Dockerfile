# The ChudMax web image: the public Strata (github.com/kingdonb/Strata) at the
# pinned SHA recorded in this directory's README (..). Strata ships no
# Dockerfile — this is phase 6's, minimal on purpose:
#   - python:3.12-slim (the published tickets-mcp image's python family);
#   - the runtime wheels only (terminal/requirements.txt — no build tools;
#     every dependency ships aarch64 wheels, so nothing compiles);
#   - non-root uid 65532 (the established image pattern);
#   - ENTRYPOINT is Strata's serve.server, so the image also runs standalone
#     (the bridge mock engine: docker run <img> --engine mock --host 0.0.0.0
#     --port 8080) — the chart passes the same args as command/args.
# First non-COPY-only image in this effort: a pip install cannot cross-compile,
# so the arm64 leg runs under qemu binfmt in CI; the sandbox (binfmt denied)
# builds amd64 only and records that honestly.
#
# Build (from a Strata checkout at the pin, with this repo's patches copied
# into it as patches/):
#   cp -r web-image/patches <strata-checkout>/patches
#   podman build -t ghcr.io/urmanac/chudmax/web:0.1.1 -f web-image/Dockerfile <strata-checkout>

# Stage 1 holds Strata's terminal/ long enough to drop what the image must not
# carry. A file deleted by a RUN after a COPY stays in the COPY layer, so the
# deletion and the patches happen here and the final stage copies the result.
#   - data/experimental-speed-projection/: a control vector made from a model's
#     activations. Strata's README beside it says the model's license (Qwen
#     Community License 1.0) applies to it, not MIT. The mock engine does not
#     load it (only Strata's installer references the path, as an opt-in), so
#     the image leaves it out instead of redistributing it.
FROM python:3.12-slim AS source
COPY terminal/ /src/terminal/
# This repo's patches on the Strata tree (web-image/patches/README.md). CI
# copies them into the build context as patches/; a hunk that no longer
# applies fails the build. `patch` stays in this stage only.
COPY patches/ /src/patches/
RUN apt-get update \
 && apt-get install -y --no-install-recommends patch \
 && cd /src \
 && for p in patches/*.patch; do patch -p1 --forward --batch < "$p" || exit 1; done \
 && rm -rf /src/terminal/data/experimental-speed-projection

FROM python:3.12-slim

# GHCR links the published image to this repo via this label.
LABEL org.opencontainers.image.source=https://github.com/urmanac/chudmax-web
# The label names the license of the image's principal content, Strata (MIT).
# It is not the whole picture: Strata's tree holds works under other licenses
# (fonts, a draft-model notice, files derived from models), and the Python
# packages and the base image carry their own. This repo's
# THIRD_PARTY_NOTICES.md lists what is known. Nothing from this repo is copied
# into the image, so its Apache-2.0 license is not named here.
LABEL org.opencontainers.image.licenses="MIT"

# Strata's MIT notice travels with its code: the license sits at the root of
# the Strata checkout, outside terminal/, so it is copied on its own.
COPY LICENSE /app/LICENSE
COPY --from=source /src/terminal/ /app/terminal/
WORKDIR /app/terminal

RUN pip install --no-cache-dir -r requirements.txt

USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["python", "-m", "serve.server"]
