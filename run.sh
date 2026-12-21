#!/usr/bin/env bash
# OIDC PQC overhead benchmark — one-command runner.
#   ./run.sh                 full run  (E1 + E2 x3 + E3 500 logins x 3 rounds; ~10-15 min on 2 vCPU)
#   MODE=quick ./run.sh      smoke test (~3-5 min)
# Optional env: LABEL (name for this machine), INSTANCE_TYPE, NOTES, OUT_ROOT (default ./results),
#               SKIP="e1 e2 e3" (skip parts), AUTO_INSTALL_DEPS=1 (install missing OS build tools), SKIP_SETUP=1
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
MODE="${MODE:-full}"
LABEL="${LABEL:-$(hostname -s 2>/dev/null || hostname)}"
OUT_ROOT="${OUT_ROOT:-$HERE/results}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="${OUT:-$OUT_ROOT/${LABEL}-${STAMP}}"
SKIP="${SKIP:-}"
mkdir -p "$OUT"
export MODE LABEL OUT
log() { printf '\n=== %s ===\n' "$*"; }
skip() { [[ " $SKIP " == *" $1 "* ]]; }

case "$MODE" in
  quick) TLS_REPS=1; TLS_N=300; E3_N=100; E3_ROUNDS=1 ;;
  full)  TLS_REPS=3; TLS_N=1500; E3_N=500; E3_ROUNDS=3 ;;
  *) echo "MODE must be quick or full"; exit 1 ;;
esac

# ---------- pinned toolchain (uv / Python / packages / OpenSSL) ----------
if [[ "${SKIP_SETUP:-0}" != 1 ]]; then
  log "Setup: pinned toolchain (see versions.env)"
  ./setup.sh
fi
# shellcheck disable=SC1091
source ./versions.env
export OSSL="$HERE/.tools/openssl-$OPENSSL_VERSION"
export LD_LIBRARY_PATH="$OSSL/lib:${LD_LIBRARY_PATH:-}" DYLD_LIBRARY_PATH="$OSSL/lib:${DYLD_LIBRARY_PATH:-}"
PYTHON="$HERE/.venv/bin/python"
export CRYPTOGRAPHY_OPENSSL_NO_LEGACY=1
[[ -x "$OSSL/bin/openssl" && -x "$PYTHON" ]] || { echo "toolchain missing; run ./setup.sh"; exit 1; }

log "Environment"
"$PYTHON" tools/envinfo.py

# ---------- E1: JWS ----------
if ! skip e1; then
  log "E1: JWS sign/verify and token sizes"
  "$PYTHON" bench_jws.py | tee "$OUT/e1.log"
fi

# ---------- E2: TLS 1.3 handshakes ----------
if ! skip e2; then
  log "E2: TLS 1.3 handshakes ($TLS_REPS x $TLS_N per combination)"
  export CERTS="$OUT/.certs"
  bash tls/mkcerts.sh
  cc -O2 -o "$OUT/.hs" tls/hs.c -I"$OSSL/include" -L"$OSSL/lib" -lssl -lcrypto -Wl,-rpath,"$OSSL/lib"
  : > "$OUT/tls_raw.jsonl"
  for rep in $(seq "$TLS_REPS"); do
    for a in rsa ecdsa mldsa44 mldsa65 mldsa87; do
      for g in X25519 X25519MLKEM768 SecP256r1MLKEM768 MLKEM768; do
        "$OUT/.hs" "$CERTS" "$a" "$g" "$TLS_N" 2>/dev/null | tee -a "$OUT/tls_raw.jsonl"
      done
    done
  done
fi

# ---------- E3: end-to-end OIDC ----------
if ! skip e3; then
  log "E3: OIDC Authorization Code flow ($E3_N logins x $E3_ROUNDS rounds x 7 configs x cold/pooled)"
  export CERTS="$OUT/.certs"
  [[ -f "$CERTS/ecdsa-chain.crt" ]] || bash tls/mkcerts.sh
  ( cd e2e && "$PYTHON" oidc_e2e.py "$E3_N" "$E3_ROUNDS" ) | tee "$OUT/e3.log"
fi

log "Summary"
"$PYTHON" tools/summarize.py "$OUT" > /dev/null
rm -rf "$OUT/.certs" "$OUT/.hs"
cat "$OUT/summary.md"
( cd "$(dirname "$OUT")" && tar czf "$(basename "$OUT").tar.gz" "$(basename "$OUT")" )
echo
echo "Results: $OUT"
echo "Archive: $OUT.tar.gz   (send this file back for cross-environment comparison)"
