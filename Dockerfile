# OIDC PQC overhead benchmark image (linux/amd64 and linux/arm64).
# The toolchain inside is installed by the same setup.sh as native runs, so versions are identical:
# uv / Python / hash-locked packages / OpenSSL are all pinned in versions.env and requirements.lock.
#   docker build -t oidc-pqc-bench .
#   docker run --rm -v "$PWD/results:/bench/results" -e LABEL=my-server oidc-pqc-bench
FROM debian:bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential perl curl ca-certificates procps \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /bench
COPY . /bench
RUN rm -rf results .tools .venv \
 && chmod +x setup.sh run.sh tls/mkcerts.sh \
 && ./setup.sh \
 && rm -rf .tools/dl .tools/uv-cache .tools/rust

ENV IN_DOCKER=1
ENTRYPOINT ["/bench/run.sh"]
