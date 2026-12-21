#!/usr/bin/env bash
# Prepare an identical toolchain on any Linux (x86_64/aarch64) or macOS machine:
#   uv (pinned, sha256-verified) -> OpenSSL (pinned, sha256-verified, built from source with -O3)
#   -> Python (pinned) -> cryptography built from verified source and statically linked to that OpenSSL
#   -> other packages (hash-locked). All experiments therefore use the same OpenSSL build on every platform.
# Everything is installed under ./.tools and ./.venv; nothing is installed system-wide except
# OS build prerequisites (compiler, make, perl, curl), which the script offers to install if missing.
#
#   ./setup.sh                    interactive
#   AUTO_INSTALL_DEPS=1 ./setup.sh  install missing OS packages without asking (uses sudo if not root)
#   FORCE=1 ./setup.sh            rebuild everything
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
# shellcheck disable=SC1091
source ./versions.env
TOOLS="$HERE/.tools"
mkdir -p "$TOOLS/dl"
say() { printf '[setup] %s\n' "$*"; }
die() { printf '[setup] ERROR: %s\n' "$*" >&2; exit 1; }

# ---------- platform ----------
OS="$(uname -s)"; ARCH="$(uname -m)"
case "$OS-$ARCH" in
  Linux-x86_64)          TRIPLE=x86_64-unknown-linux-gnu ;;
  Linux-aarch64|Linux-arm64) TRIPLE=aarch64-unknown-linux-gnu ;;
  Darwin-x86_64)         TRIPLE=x86_64-apple-darwin ;;
  Darwin-arm64)          TRIPLE=aarch64-apple-darwin ;;
  *) die "unsupported platform $OS-$ARCH" ;;
esac
if [[ "$OS" == Linux ]] && ldd --version 2>&1 | grep -qi musl; then
  die "musl-based Linux (e.g. Alpine) is not supported; use the Docker image or a glibc distribution"
fi
sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }
fetch() { # url dest sha256
  if [[ ! -f "$2" ]] || [[ "$(sha256 "$2")" != "$3" ]]; then
    say "downloading $(basename "$2")"
    curl -fsSL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"
  fi
  [[ "$(sha256 "$2")" == "$3" ]] || { rm -f "$2"; die "checksum mismatch for $(basename "$2")"; }
}

# ---------- OS prerequisites ----------
missing=()
for c in curl tar make perl; do command -v "$c" >/dev/null || missing+=("$c"); done
command -v cc >/dev/null || command -v gcc >/dev/null || command -v clang >/dev/null || missing+=("cc")
if [[ "$OS" == Linux ]] && command -v perl >/dev/null && ! perl -MIPC::Cmd -MFile::Compare -e1 2>/dev/null; then
  missing+=("perl-core-modules")
fi
if ((${#missing[@]})); then
  say "missing prerequisites: ${missing[*]}"
  SUDO=""; [[ "$(id -u)" -ne 0 ]] && SUDO="sudo"
  if [[ "$OS" == Darwin ]]; then
    cmd="xcode-select --install"
  elif command -v apt-get >/dev/null; then
    cmd="$SUDO apt-get update && $SUDO apt-get install -y build-essential perl curl ca-certificates"
  elif command -v dnf >/dev/null; then
    cmd="$SUDO dnf install -y gcc make perl-core curl tar"
  elif command -v yum >/dev/null; then
    cmd="$SUDO yum install -y gcc make perl-core curl tar"
  elif command -v zypper >/dev/null; then
    cmd="$SUDO zypper install -y gcc make perl curl tar"
  else
    die "install a C compiler, make, perl (with core modules) and curl, then rerun"
  fi
  if [[ "${AUTO_INSTALL_DEPS:-0}" == 1 ]]; then
    ans=y
  elif [[ -t 0 ]]; then
    read -r -p "[setup] run: $cmd ? [y/N] " ans
  else
    ans=n
  fi
  [[ "$ans" =~ ^[Yy]$ ]] || die "prerequisites missing; run this yourself and retry: $cmd"
  eval "$cmd"
fi

# ---------- uv ----------
UV="$TOOLS/uv-$UV_VERSION/uv"
if [[ "${FORCE:-0}" == 1 || ! -x "$UV" ]]; then
  var="UV_SHA256_${TRIPLE//-/_}"
  fetch "https://github.com/astral-sh/uv/releases/download/$UV_VERSION/uv-$TRIPLE.tar.gz" "$TOOLS/dl/uv-$TRIPLE.tar.gz" "${!var}"
  mkdir -p "$TOOLS/uv-$UV_VERSION"
  tar xzf "$TOOLS/dl/uv-$TRIPLE.tar.gz" -C "$TOOLS/uv-$UV_VERSION" --strip-components=1
fi
"$UV" --version | grep -q "uv $UV_VERSION" || die "uv version mismatch"
export UV_PYTHON_INSTALL_DIR="$TOOLS/python" UV_CACHE_DIR="$TOOLS/uv-cache" UV_PYTHON_PREFERENCE=only-managed UV_NO_CONFIG=1

# ---------- OpenSSL ----------
OSSL="$TOOLS/openssl-$OPENSSL_VERSION"
if [[ "${FORCE:-0}" == 1 || ! -x "$OSSL/bin/openssl" || ! -f "$OSSL/ssl/openssl.cnf" ]]; then
  fetch "https://github.com/openssl/openssl/releases/download/openssl-$OPENSSL_VERSION/openssl-$OPENSSL_VERSION.tar.gz" \
        "$TOOLS/dl/openssl-$OPENSSL_VERSION.tar.gz" "$OPENSSL_SHA256"
  say "building OpenSSL $OPENSSL_VERSION (one-time, ~5-10 min)"
  rm -rf "$TOOLS/src-openssl" && mkdir -p "$TOOLS/src-openssl"
  tar xzf "$TOOLS/dl/openssl-$OPENSSL_VERSION.tar.gz" -C "$TOOLS/src-openssl" --strip-components=1
  ncpu="$(getconf _NPROCESSORS_ONLN 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 2)"
  # shellcheck disable=SC2086
  ( cd "$TOOLS/src-openssl" && ./Configure --prefix="$OSSL" --libdir=lib $OPENSSL_CONFIGURE_FLAGS > "$TOOLS/openssl-build.log" 2>&1 \
    && make -j"$ncpu" >> "$TOOLS/openssl-build.log" 2>&1 && make install_sw install_ssldirs >> "$TOOLS/openssl-build.log" 2>&1 ) \
    || die "OpenSSL build failed; see $TOOLS/openssl-build.log"
  rm -rf "$TOOLS/src-openssl"
fi

# ---------- Python ----------
if [[ "${FORCE:-0}" == 1 || ! -x .venv/bin/python ]] || ! .venv/bin/python -c "import sys; assert sys.version.split()[0] == '$PYTHON_VERSION'" 2>/dev/null; then
  say "installing Python $PYTHON_VERSION (managed by uv)"
  "$UV" python install "$PYTHON_VERSION"
  rm -rf .venv
  "$UV" venv --python "$PYTHON_VERSION" .venv
fi
export CRYPTOGRAPHY_OPENSSL_NO_LEGACY=1

# ---------- other packages (hash-locked; cffi is also a runtime dependency of cryptography) ----------
say "installing hash-locked packages"
"$UV" pip install --python .venv/bin/python --require-hashes --no-deps --no-build -r requirements.lock

# ---------- cryptography from source, statically linked to the pinned OpenSSL ----------
crypto_ok() {
  .venv/bin/python - <<EOF 2>/dev/null
import cryptography
from cryptography.hazmat.backends.openssl.backend import backend
assert cryptography.__version__ == "$CRYPTOGRAPHY_VERSION"
assert backend.openssl_version_text().startswith("OpenSSL $OPENSSL_VERSION ")
EOF
}
if [[ "${FORCE:-0}" == 1 ]] || ! crypto_ok; then
  fetch "$CRYPTOGRAPHY_SDIST_URL" "$TOOLS/dl/cryptography-$CRYPTOGRAPHY_VERSION.tar.gz" "$CRYPTOGRAPHY_SDIST_SHA256"
  export RUSTUP_HOME="$TOOLS/rust/rustup" CARGO_HOME="$TOOLS/rust/cargo"
  if [[ ! -x "$CARGO_HOME/bin/cargo" ]] || ! "$CARGO_HOME/bin/rustc" --version | grep -q "rustc $RUST_VERSION "; then
    var="RUSTUP_SHA256_${TRIPLE//-/_}"
    fetch "https://static.rust-lang.org/rustup/archive/$RUSTUP_VERSION/$TRIPLE/rustup-init" "$TOOLS/dl/rustup-init-$TRIPLE" "${!var}"
    chmod +x "$TOOLS/dl/rustup-init-$TRIPLE"
    say "installing Rust $RUST_VERSION (temporary, for building cryptography)"
    "$TOOLS/dl/rustup-init-$TRIPLE" -y -q --no-modify-path --profile minimal --default-toolchain "$RUST_VERSION" >/dev/null
  fi
  say "building cryptography $CRYPTOGRAPHY_VERSION against OpenSSL $OPENSSL_VERSION (one-time, ~2-5 min)"
  PATH="$CARGO_HOME/bin:$PATH" OPENSSL_DIR="$OSSL" OPENSSL_STATIC=1 OPENSSL_NO_VENDOR=1 \
    "$UV" pip install --python .venv/bin/python --reinstall-package cryptography --no-deps \
      --no-binary cryptography --build-constraints build-constraints.txt \
      "$TOOLS/dl/cryptography-$CRYPTOGRAPHY_VERSION.tar.gz" > "$TOOLS/cryptography-build.log" 2>&1 \
    || die "cryptography build failed; see $TOOLS/cryptography-build.log"
  crypto_ok || die "cryptography does not report OpenSSL $OPENSSL_VERSION"
  [[ "${KEEP_RUST:-0}" == 1 ]] || rm -rf "$TOOLS/rust"
fi

# ---------- verify ----------
export LD_LIBRARY_PATH="$OSSL/lib:${LD_LIBRARY_PATH:-}" DYLD_LIBRARY_PATH="$OSSL/lib:${DYLD_LIBRARY_PATH:-}"
got_ossl="$("$OSSL/bin/openssl" version | awk '{print $2}')"
[[ "$got_ossl" == "$OPENSSL_VERSION" ]] || die "OpenSSL $got_ossl != $OPENSSL_VERSION"
.venv/bin/python - <<EOF || die "Python environment check failed"
import sys, cryptography, OpenSSL
from cryptography.hazmat.backends.openssl.backend import backend
from cryptography.hazmat.primitives.asymmetric import mldsa, mlkem
assert sys.version.split()[0] == "$PYTHON_VERSION", sys.version
assert cryptography.__version__ == "$CRYPTOGRAPHY_VERSION", cryptography.__version__
assert OpenSSL.__version__ == "$PYOPENSSL_VERSION", OpenSSL.__version__
wo = backend.openssl_version_text()
assert wo.startswith("OpenSSL $OPENSSL_VERSION "), wo
mldsa.MLDSA44PrivateKey.generate()
print(f"[setup] Python {sys.version.split()[0]} | cryptography {cryptography.__version__} ({wo}) | pyOpenSSL {OpenSSL.__version__}")
EOF
CC_BIN="$(command -v cc || command -v gcc || command -v clang)"
cat > "$TOOLS/STAMP" <<EOF
uv=$UV_VERSION
python=$PYTHON_VERSION
cryptography=$CRYPTOGRAPHY_VERSION (source build, static OpenSSL $OPENSSL_VERSION)
rust=$RUST_VERSION
pyopenssl=$PYOPENSSL_VERSION
openssl=$OPENSSL_VERSION
openssl_configure=$OPENSSL_CONFIGURE_FLAGS
compiler=$("$CC_BIN" --version 2>/dev/null | head -1)
EOF
say "OpenSSL $got_ossl at $OSSL"
"$UV" cache prune -q >/dev/null 2>&1 || true
say "toolchain ready"
