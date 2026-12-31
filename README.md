# OIDC PQC Overhead Benchmark (portable edition)

**English** | [日本語](README.ja.md)

This package measures the performance overhead of making OpenID Connect post-quantum ready (ML-DSA token signatures, hybrid TLS key exchange, ML-DSA certificates) on any server or cloud VM, and compares the results across environments. It runs the same experiments (E1–E3) as the paper "Post-Quantum OpenID Connect" ([arXiv:2612.40065](https://arxiv.org/abs/2612.40065)).

**The scripts pin the versions of Python, the libraries and OpenSSL for you.** The system Python and OpenSSL are not used.

## Quick start

```
LABEL=aws-c7i-large INSTANCE_TYPE=c7i.large ./run.sh
```

This one command prepares the toolchain, runs the measurements, summarizes them and archives the results. The first run spends 5–15 minutes preparing the toolchain (building OpenSSL and cryptography); later runs take a few seconds.

If a C compiler, make, perl or curl is missing, the script asks before installing it. To install without asking, run `AUTO_INSTALL_DEPS=1 ./run.sh` (sudo is used when not running as root).

## Pinned versions

| Component | Version | How it is pinned |
| --- | --- | --- |
| uv (Python manager) | 0.14.0 | Official release, verified by SHA-256 |
| OpenSSL | 3.6.5 | Official tarball, verified by SHA-256, built from source with the same configuration and `-O3` |
| Python | 3.13.18 | uv-distributed build installed into `.tools/python` |
| cryptography | 50.0.1 | Official source, verified by SHA-256, built and statically linked against the OpenSSL 3.6.5 above |
| Rust (to build cryptography) | 1.100.1 | Official rustup 1.29.4, verified by SHA-256; removed after the build |
| pyOpenSSL and others | 26.5.1 (cffi 2.1.1, pycparser 3.12) | Hash-locked in `requirements.lock` |

**E1–E3 all use the same OpenSSL 3.6.5 (`-O3`).** The published cryptography wheels bundle OpenSSL builds that differ by platform; the macOS arm64 wheel is built without optimization, which makes ML-DSA and other algorithms several times slower. To avoid this, cryptography is built from source. The OpenSSL version and compiler flags actually used are recorded in `cryptography.openssl_cflags` in `env.json`.

The pinned values live in `versions.env`, `requirements.lock` and `build-constraints.txt`. Everything is installed into `.tools/` (about 0.5 GB) and `.venv/` inside this folder; nothing is installed system-wide.

Only the C compiler comes from the system (to build OpenSSL and the measurement harness). Its version is recorded in `env.json`.

## Running

### A. Native (Linux x86_64 / aarch64, macOS)

```
./run.sh                 # full run (about 10–15 min on 2 vCPUs, plus first-time setup)
MODE=quick ./run.sh      # smoke test (about 2–3 min, plus first-time setup)
./setup.sh               # prepare the toolchain only
```

Supported: glibc-based Linux (Ubuntu, Debian, RHEL family, Amazon Linux, SUSE) and macOS. For musl-based systems such as Alpine, use Docker.

### B. Docker

```
docker build -t oidc-pqc-bench .
mkdir -p results
docker run --rm -v "$PWD/results:/bench/results" -e LABEL=aws-c7i-large -e INSTANCE_TYPE=c7i.large oidc-pqc-bench
```

The image runs the same `setup.sh`, so the versions are identical to a native run.

### Environment variables

| Variable | Meaning | Default |
| --- | --- | --- |
| `LABEL` | Environment name shown in comparison tables | host name |
| `INSTANCE_TYPE` | Instance type or similar (optional) | empty |
| `NOTES` | Free-form notes (optional) | empty |
| `MODE` | `full` or `quick` | `full` |
| `SKIP` | Experiments to skip (e.g. `"e3"`) | empty |
| `AUTO_INSTALL_DEPS` | `1` installs missing OS packages without asking | `0` |
| `FORCE` | `1` makes `setup.sh` rebuild the toolchain | `0` |
| `KEEP_RUST` | `1` keeps Rust after the build | `0` |
| `OUT_ROOT` | Output directory for results | `./results` |

## What is measured

| Experiment | Content | Approx. time (2 vCPUs) |
| --- | --- | --- |
| E1 | JWS sign/verify time and token size (RS256, ES256, EdDSA, ML-DSA-44/65/87, composite) | about 1.5 min |
| E2 | TLS 1.3 full-handshake CPU time and bytes sent (5 certificate types × 4 key exchanges, 1,500 handshakes × 3) | about 5 min |
| E3 | Authorization code flow with OP, RP and RS as separate processes (7 configurations × cold/pooled, 500 logins × 3 rounds) | about 5 min |

## Results

Each run writes the following files to `results/<LABEL>-<timestamp>/` and packs them into a `.tar.gz` of the same name.

- `env.json`: CPU, core count, OS, virtualization, versions, and `pinned_ok` (whether the run used the pinned versions). `cpu_detail` holds the CPU family and model, cache sizes, the reported clock and, on x86-64, the effective clock and TSC rate measured before the benchmark. The clock reported inside a virtual machine can be nominal, so use the measured one. Runs recorded before 31 December 2026 do not have `cpu_detail`
- `jws.json`, `tls_raw.jsonl`, `e2e_runs.json`: raw data
- `summary.json`, `summary.md`: summary (medians, increase over configuration A′, WAN model)

## Comparing environments

Collect the `.tar.gz` files from each environment in one place and run:

```
.venv/bin/python tools/compare.py results/*.tar.gz data/cloud-xeon-2vcpu-sandbox -o compare
```

This produces `compare.html` (environment list, key ratios, E1–E3 comparison tables) and `compare.csv` (one row of key metrics per environment). Leave out any result whose "Pinned toolchain" is not `yes`, because its versions differ. You can also add the published data in `data/` (below) to the comparison.

## Published data (`data/`)

These are the measurements used in the paper. Version 1 used the first five machines; version 2 adds the two contributed ones below, which makes seven. All were taken with the same pinned toolchain (OpenSSL 3.6.5 `-O3`, cryptography 50.0.1 built from source) in `MODE=full`.

| Directory | CPU | Notes |
| --- | --- | --- |
| `apple-m6-mac-mini` | Apple M6 | Mac mini |
| `apple-m2-macbook-air` | Apple M2 | MacBook Air |
| `cloud-xeon-2vcpu-sandbox` | Intel Xeon (2 vCPUs) | Container on a cloud VM; the paper's reference environment |
| `azure-epyc7763-4vcpu` | AMD EPYC 7763 (4 vCPUs) | Azure VM, Standard_D4as_v5 |
| `intel-celeron-n5095` | Intel Celeron N5095 | Small-form-factor PC |

The following three are kept as records and are not used in comparisons:

- `apple-m2-macbook-air-wheel-unoptimized`: run with an earlier version that used the published cryptography wheel. Its bundled OpenSSL was built without optimization, so ML-DSA-44 signing appears about 9.5 times slower. This is why cryptography is now built from source.
- `azure-epyc7763-4vcpu-b4as-v2-burstable`: an earlier run on a burstable size (Standard_B4as_v2). It varied by 19% between runs and was replaced by the Standard_D4as_v5 run (3%).
- `cloud-xeon-2vcpu-sandbox-wheel-openssl402`: the measurement for the paper's first draft (E1 and E3 used OpenSSL 4.0.2 bundled in the wheel).

`data/compare-7env.html` and `data/compare-7env.csv` combine all seven machines of version 2 using `tools/compare.py`; the laptop has token measurements (E1) only. `data/compare-5env.html` and `data/compare-5env.csv` are the same comparison for the five machines of version 1.

### Contributed runs

Runs by other people with the same pinned toolchain in `MODE=full`. They were made after version 1 of the paper and are included in version 2.

| Directory | CPU | Notes | Contributed by |
| --- | --- | --- | --- |
| `xeon-icelake-6vcpu-kvm` | Intel Xeon, Ice Lake (6 vCPUs) | oVirt/KVM guest; the vCPUs are presented as six single-core sockets. GCC 16.2.0 | Mayur Agnihotri, Head of Threat Research, StraightArc Technologies Pvt Ltd ([ORCID 0009-0007-0137-3780](https://orcid.org/0009-0007-0137-3780)) |
| `wsl2-x86_64-8vcpu` | Intel Core i5-8265U (8 threads) | Laptop, Kali Linux on WSL2, idle and on mains power. E1 only. GCC 15.2.0 | Mayur Agnihotri (as above) |

`wsl2-x86_64-8vcpu-first-run` is kept as a record and is not used in comparisons. It is an earlier full run on the same laptop with the same toolchain, before the machine was idle and on mains power. ML-DSA-44 signing came out at 30.2 times ES256 there, against 20.6 times in the clean run, and cold-login medians varied by up to 65.5% between rounds. Its byte counts are identical to every other run.

### Compiler and AVX-512 test

`data/openssl-variants/openssl-variants.json` holds a separate test of how much the C compiler and AVX-512 affect ML-DSA-44. It is not a harness run: it uses `openssl speed` on one cloud Xeon (2.1 GHz, 2 vCPUs), 15 rounds per variant, so do not compare its values with E1. All variants build OpenSSL 3.6.5 with the same options as `setup.sh`.

| Variant | ML-DSA-44 sign, median (µs) |
| --- | --- |
| GCC 13.3.0 | 542 |
| GCC 13.3.0, AVX-512 masked with `OPENSSL_ia32cap` | 581 |
| GCC 14.2.0 | 552 |
| Clang 18.1.3 | 485 |

The machine is a shared VM and single rounds ranged from 438 to 1,010 µs. To repeat the test, build OpenSSL once per compiler (`CC=gcc-14 ./Configure --prefix=PREFIX --libdir=lib no-docs no-tests -O3`), then run on Linux:

```
python3 tools/openssl_variants.py 15 out.json gcc13=PREFIX1 gcc13-noavx512=PREFIX1:noavx512 gcc14=PREFIX2 clang18=PREFIX3
```

## Tips for accurate measurements

- Keep the machine otherwise idle during a run. In the cloud, avoid burstable instances (such as AWS t-series) and prefer instances close to dedicated.
- For the cryptographic primitives (E1, E2), ratios (e.g. ML-DSA-44 sign ÷ ES256 sign) compare across environments better than absolute values. For the end-to-end flow (E3), percentage increases depend on the harness's fixed costs, so also look at the absolute difference from configuration A′ (ms).
- `MODE=quick` is noisy; use `full` results for comparisons.
- All traffic uses the loopback interface. WAN effects appear as model values under `wan` in `summary.json`.

## Citation

If you use this benchmark or its data, please cite the paper:

```bibtex
@misc{fujie2026pqoidc,
  title         = {Post-Quantum {OpenID} {Connect}: Measuring the Performance Overhead of {ML-DSA} Token Signatures and Hybrid {TLS} in Authorization Code Flows},
  author        = {Fujie, Naohiro and Suzuki, Shigeya},
  year          = {2026},
  eprint        = {2612.40065},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CR},
  doi           = {10.48550/arXiv.2612.40065},
  url           = {https://arxiv.org/abs/2612.40065}
}
```

## License

MIT License (see `LICENSE`).
