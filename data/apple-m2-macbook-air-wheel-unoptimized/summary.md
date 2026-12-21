# OIDC PQC benchmark: apple-m2-macbook-air-wheel-unoptimized

- CPU: Apple M2 (8 logical, arm64)
- OS: macOS-27.2.1-arm64-arm-64bit-Mach-O  container=False  virt=
- cryptography 50.0.1 / OpenSSL 4.0.2 25 Aug 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-21T03:25:06+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 1262.9 | 28.0 |
| ES256 | 643 | 25.0 | 60.1 |
| Ed25519 | 643 | 84.5 | 184.5 |
| ML-DSA-44 | 3789 | 3083.5 | 517.6 |
| ML-DSA-65 | 4974 | 4821.7 | 753.8 |
| ML-DSA-87 | 6732 | 6139.0 | 1099.3 |
| ML-DSA-44-ES256 | 3882 | 3016.5 | 579.6 |
| ML-DSA-65-ES256 | 5068 | 4656.7 | 812.8 |
| ML-DSA-44-Ed25519 | 3885 | 3071.2 | 705.0 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|
| ecdsa | MLKEM768 | 280 | 99 | 1455 | 2448 |
| ecdsa | SecP256r1MLKEM768 | 343 | 162 | 1520 | 2513 |
| ecdsa | X25519 | 293 | 126 | 309 | 1393 |
| ecdsa | X25519MLKEM768 | 337 | 154 | 1487 | 2481 |
| mldsa44 | MLKEM768 | 336 | 412 | 1455 | 11995 |
| mldsa44 | SecP256r1MLKEM768 | 399 | 468 | 1520 | 12060 |
| mldsa44 | X25519 | 347 | 442 | 309 | 10939 |
| mldsa44 | X25519MLKEM768 | 391 | 463 | 1487 | 12027 |
| mldsa65 | MLKEM768 | 449 | 606 | 1455 | 15942 |
| mldsa65 | SecP256r1MLKEM768 | 515 | 696 | 1520 | 16007 |
| mldsa65 | X25519 | 462 | 642 | 309 | 14886 |
| mldsa65 | X25519MLKEM768 | 508 | 680 | 1487 | 15974 |
| mldsa87 | MLKEM768 | 635 | 703 | 1455 | 21176 |
| mldsa87 | SecP256r1MLKEM768 | 714 | 787 | 1520 | 21241 |
| mldsa87 | X25519 | 648 | 719 | 309 | 20120 |
| mldsa87 | X25519MLKEM768 | 693 | 775 | 1487 | 21208 |
| rsa | MLKEM768 | 180 | 593 | 1455 | 3419 |
| rsa | SecP256r1MLKEM768 | 244 | 658 | 1520 | 3484 |
| rsa | X25519 | 192 | 622 | 309 | 2363 |
| rsa | X25519MLKEM768 | 236 | 650 | 1487 | 3451 |

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
| A | cold | 10.75 | +49% | 3.87/3.69/0.66 |
| A' | cold | 7.19 | +0% | 1.47/2.55/0.71 |
| B | cold | 8.92 | +24% | 1.71/3.20/0.84 |
| C | cold | 18.08 | +151% | 7.89/6.55/1.30 |
| D | cold | 18.78 | +161% | 8.12/6.64/1.36 |
| E | cold | 29.99 | +317% | 13.72/12.35/4.25 |
| F | cold | 43.36 | +503% | 20.89/17.60/6.26 |
| A | pooled | 7.62 | +87% | 3.29/2.08/0.08 |
| A' | pooled | 4.07 | +0% | 0.89/0.92/0.12 |
| B | pooled | 4.96 | +22% | 1.02/1.05/0.12 |
| C | pooled | 14.44 | +254% | 7.18/4.35/0.58 |
| D | pooled | 14.83 | +264% | 7.47/4.52/0.65 |
| E | pooled | 20.35 | +400% | 10.13/7.51/0.58 |
| F | pooled | 29.65 | +628% | 15.68/10.90/0.83 |
