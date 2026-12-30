# OIDC PQC benchmark: wsl2-x86_64-8vcpu

- CPU: Intel(R) Core(TM) i5-8265U CPU @ 1.60GHz (8 logical, x86_64)
- OS: Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.43  container=False  virt=wsl
- cryptography 50.0.1 / OpenSSL 3.6.5 29 Sep 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-29T15:45:56+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 565.7 | 23.6 |
| ES256 | 643 | 34.2 | 73.0 |
| Ed25519 | 643 | 36.9 | 114.6 |
| ML-DSA-44 | 3789 | 704.2 | 143.1 |
| ML-DSA-65 | 4974 | 1045.0 | 216.0 |
| ML-DSA-87 | 6732 | 1293.4 | 401.3 |
| ML-DSA-44-ES256 | 3882 | 721.0 | 219.9 |
| ML-DSA-65-ES256 | 5068 | 1170.3 | 293.9 |
| ML-DSA-44-Ed25519 | 3885 | 736.1 | 256.9 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
