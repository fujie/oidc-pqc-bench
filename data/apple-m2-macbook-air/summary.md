# OIDC PQC benchmark: apple-m2-macbook-air

- CPU: Apple M2 (8 logical, arm64)
- OS: macOS-27.2.1-arm64-arm-64bit-Mach-O  container=False  virt=
- cryptography 50.0.1 / OpenSSL 3.6.5 29 Sep 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-21T04:17:21+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 516.9 | 16.1 |
| ES256 | 643 | 19.5 | 52.6 |
| Ed25519 | 643 | 26.9 | 76.7 |
| ML-DSA-44 | 3789 | 323.0 | 65.8 |
| ML-DSA-65 | 4974 | 543.5 | 100.9 |
| ML-DSA-87 | 6732 | 607.5 | 159.5 |
| ML-DSA-44-ES256 | 3882 | 342.5 | 118.6 |
| ML-DSA-65-ES256 | 5068 | 566.6 | 154.7 |
| ML-DSA-44-Ed25519 | 3885 | 357.8 | 142.5 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|
| ecdsa | MLKEM768 | 281 | 99 | 1455 | 2447 |
| ecdsa | SecP256r1MLKEM768 | 344 | 162 | 1520 | 2512 |
| ecdsa | X25519 | 294 | 126 | 309 | 1391 |
| ecdsa | X25519MLKEM768 | 338 | 155 | 1487 | 2478 |
| mldsa44 | MLKEM768 | 336 | 411 | 1455 | 11995 |
| mldsa44 | SecP256r1MLKEM768 | 399 | 479 | 1520 | 12060 |
| mldsa44 | X25519 | 348 | 442 | 309 | 10939 |
| mldsa44 | X25519MLKEM768 | 394 | 470 | 1487 | 12027 |
| mldsa65 | MLKEM768 | 453 | 628 | 1455 | 15942 |
| mldsa65 | SecP256r1MLKEM768 | 514 | 674 | 1520 | 16007 |
| mldsa65 | X25519 | 463 | 644 | 309 | 14886 |
| mldsa65 | X25519MLKEM768 | 507 | 669 | 1487 | 15974 |
| mldsa87 | MLKEM768 | 637 | 718 | 1455 | 21176 |
| mldsa87 | SecP256r1MLKEM768 | 701 | 775 | 1520 | 21241 |
| mldsa87 | X25519 | 649 | 748 | 309 | 20120 |
| mldsa87 | X25519MLKEM768 | 693 | 787 | 1487 | 21208 |
| rsa | MLKEM768 | 181 | 596 | 1455 | 3419 |
| rsa | SecP256r1MLKEM768 | 245 | 658 | 1520 | 3484 |
| rsa | X25519 | 194 | 625 | 309 | 2363 |
| rsa | X25519MLKEM768 | 238 | 650 | 1487 | 3451 |

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
| A | cold | 6.05 | +30% | 1.82/1.99/0.38 |
| A' | cold | 4.66 | +0% | 0.86/1.53/0.41 |
| B | cold | 5.00 | +7% | 0.92/1.66/0.44 |
| C | cold | 5.96 | +28% | 1.58/2.02/0.47 |
| D | cold | 6.21 | +33% | 1.78/2.20/0.56 |
| E | cold | 6.52 | +40% | 2.26/2.49/0.81 |
| F | cold | 8.24 | +77% | 3.13/3.20/1.09 |
| A | pooled | 4.16 | +57% | 1.54/1.07/0.07 |
| A' | pooled | 2.65 | +0% | 0.60/0.63/0.11 |
| B | pooled | 2.89 | +9% | 0.60/0.63/0.11 |
| C | pooled | 3.87 | +46% | 1.23/0.99/0.13 |
| D | pooled | 4.19 | +58% | 1.36/1.07/0.19 |
| E | pooled | 4.23 | +60% | 1.56/1.33/0.13 |
| F | pooled | 5.35 | +102% | 2.25/1.77/0.17 |
