# OIDC PQC benchmark: claude-sandbox

- CPU: Intel(R) Xeon(R) Processor @ 2.30GHz (2 logical, x86_64)
- OS: Linux-6.18.44-fc-v3140-x86_64-with-glibc2.39  container=False  virt=docker
- cryptography 50.0.1 / OpenSSL 3.6.5 29 Sep 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-21T03:59:05+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 291.5 | 18.9 |
| ES256 | 643 | 31.1 | 88.3 |
| Ed25519 | 643 | 28.6 | 85.7 |
| ML-DSA-44 | 3789 | 454.7 | 111.4 |
| ML-DSA-65 | 4974 | 688.0 | 139.9 |
| ML-DSA-87 | 6732 | 810.3 | 217.5 |
| ML-DSA-44-ES256 | 3882 | 476.7 | 157.7 |
| ML-DSA-65-ES256 | 5068 | 721.1 | 206.9 |
| ML-DSA-44-Ed25519 | 3885 | 481.0 | 179.3 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|
| ecdsa | MLKEM768 | 393 | 146 | 1455 | 2448 |
| ecdsa | SecP256r1MLKEM768 | 498 | 240 | 1520 | 2512 |
| ecdsa | X25519 | 379 | 160 | 309 | 1391 |
| ecdsa | X25519MLKEM768 | 486 | 220 | 1487 | 2480 |
| mldsa44 | MLKEM768 | 504 | 588 | 1455 | 11995 |
| mldsa44 | SecP256r1MLKEM768 | 617 | 694 | 1520 | 12060 |
| mldsa44 | X25519 | 486 | 598 | 309 | 10939 |
| mldsa44 | X25519MLKEM768 | 574 | 664 | 1487 | 12027 |
| mldsa65 | MLKEM768 | 762 | 983 | 1455 | 15942 |
| mldsa65 | SecP256r1MLKEM768 | 795 | 990 | 1520 | 16007 |
| mldsa65 | X25519 | 666 | 897 | 309 | 14886 |
| mldsa65 | X25519MLKEM768 | 750 | 959 | 1487 | 15974 |
| mldsa87 | MLKEM768 | 919 | 993 | 1455 | 21176 |
| mldsa87 | SecP256r1MLKEM768 | 1040 | 1115 | 1520 | 21241 |
| mldsa87 | X25519 | 950 | 1040 | 309 | 20120 |
| mldsa87 | X25519MLKEM768 | 1131 | 1157 | 1487 | 21208 |
| rsa | MLKEM768 | 275 | 420 | 1455 | 3419 |
| rsa | SecP256r1MLKEM768 | 385 | 519 | 1520 | 3484 |
| rsa | X25519 | 263 | 438 | 309 | 2363 |
| rsa | X25519MLKEM768 | 350 | 491 | 1487 | 3451 |

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
| A | cold | 8.23 | +21% | 2.65/3.73/0.94 |
| A' | cold | 6.80 | +0% | 1.88/3.20/0.92 |
| B | cold | 7.43 | +9% | 2.04/3.45/1.01 |
| C | cold | 9.10 | +34% | 3.06/4.00/1.09 |
| D | cold | 9.82 | +44% | 3.41/4.29/1.21 |
| E | cold | 9.90 | +46% | 4.17/4.70/1.56 |
| F | cold | 13.12 | +93% | 5.69/6.21/2.11 |
| A | pooled | 4.96 | +14% | 1.97/1.74/0.22 |
| A' | pooled | 4.36 | +0% | 1.34/1.39/0.26 |
| B | pooled | 4.52 | +4% | 1.30/1.39/0.23 |
| C | pooled | 6.60 | +51% | 2.59/2.14/0.30 |
| D | pooled | 6.46 | +48% | 2.56/2.17/0.42 |
| E | pooled | 7.01 | +61% | 3.07/2.70/0.31 |
| F | pooled | 10.08 | +131% | 4.68/3.91/0.43 |
