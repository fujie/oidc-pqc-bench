# OIDC PQC benchmark: claude-sandbox

- CPU: Intel(R) Xeon(R) Processor @ 2.30GHz (2 logical, x86_64)
- OS: Linux-6.18.44-fc-v3140-x86_64-with-glibc2.39  container=False  virt=docker
- cryptography 50.0.1 / OpenSSL 4.0.2 25 Aug 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-20T08:30:00+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 288.1 | 18.4 |
| ES256 | 643 | 23.0 | 64.3 |
| Ed25519 | 643 | 29.1 | 88.9 |
| ML-DSA-44 | 3789 | 464.9 | 92.2 |
| ML-DSA-65 | 4974 | 710.8 | 138.6 |
| ML-DSA-87 | 6732 | 834.5 | 216.0 |
| ML-DSA-44-ES256 | 3882 | 485.4 | 157.9 |
| ML-DSA-65-ES256 | 5068 | 759.9 | 206.8 |
| ML-DSA-44-Ed25519 | 3885 | 468.1 | 181.1 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|
| ecdsa | MLKEM768 | 395 | 147 | 1455 | 2448 |
| ecdsa | SecP256r1MLKEM768 | 493 | 238 | 1520 | 2513 |
| ecdsa | X25519 | 472 | 207 | 309 | 1393 |
| ecdsa | X25519MLKEM768 | 469 | 213 | 1487 | 2481 |
| mldsa44 | MLKEM768 | 516 | 599 | 1455 | 11995 |
| mldsa44 | SecP256r1MLKEM768 | 631 | 702 | 1520 | 12060 |
| mldsa44 | X25519 | 508 | 619 | 309 | 10939 |
| mldsa44 | X25519MLKEM768 | 582 | 673 | 1487 | 12027 |
| mldsa65 | MLKEM768 | 662 | 864 | 1455 | 15942 |
| mldsa65 | SecP256r1MLKEM768 | 791 | 986 | 1520 | 16007 |
| mldsa65 | X25519 | 676 | 909 | 309 | 14886 |
| mldsa65 | X25519MLKEM768 | 738 | 956 | 1487 | 15974 |
| mldsa87 | MLKEM768 | 940 | 1011 | 1455 | 21176 |
| mldsa87 | SecP256r1MLKEM768 | 1033 | 1096 | 1520 | 21241 |
| mldsa87 | X25519 | 981 | 1106 | 309 | 20120 |
| mldsa87 | X25519MLKEM768 | 994 | 1072 | 1487 | 21208 |
| rsa | MLKEM768 | 285 | 436 | 1455 | 3419 |
| rsa | SecP256r1MLKEM768 | 400 | 530 | 1520 | 3484 |
| rsa | X25519 | 285 | 462 | 309 | 2363 |
| rsa | X25519MLKEM768 | 358 | 496 | 1487 | 3451 |

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
| A | cold | 7.38 | +14% | 2.40/3.44/0.84 |
| A' | cold | 6.50 | +0% | 1.74/2.98/0.86 |
| B | cold | 6.29 | -3% | 1.96/3.30/0.94 |
| C | cold | 8.76 | +35% | 3.20/3.64/0.94 |
| D | cold | 9.41 | +45% | 3.40/3.90/1.10 |
| E | cold | 9.06 | +39% | 3.78/4.32/1.44 |
| F | cold | 12.75 | +96% | 5.64/5.90/2.06 |
| A | pooled | 4.46 | +22% | 1.64/1.46/0.16 |
| A' | pooled | 3.65 | +0% | 1.04/1.14/0.20 |
| B | pooled | 4.23 | +16% | 1.24/1.32/0.22 |
| C | pooled | 5.15 | +41% | 2.02/1.62/0.22 |
| D | pooled | 6.11 | +68% | 2.36/1.98/0.36 |
| E | pooled | 5.72 | +57% | 2.54/2.18/0.24 |
| F | pooled | 7.75 | +113% | 3.62/3.00/0.32 |
