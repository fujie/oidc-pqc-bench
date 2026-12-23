# OIDC PQC benchmark: azure-epyc7763-4vcpu-b4as-v2-burstable

- CPU: AMD EPYC 7763 64-Core Processor (4 logical, x86_64)
- OS: Linux-7.0.0-1017-azure-x86_64-with-glibc2.39  container=False  virt=microsoft
- cryptography 50.0.1 / OpenSSL 3.6.5 29 Sep 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-21T04:31:01+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 669.2 | 24.3 |
| ES256 | 643 | 29.6 | 74.4 |
| Ed25519 | 643 | 37.1 | 112.9 |
| ML-DSA-44 | 3789 | 635.1 | 128.6 |
| ML-DSA-65 | 4974 | 1068.5 | 197.3 |
| ML-DSA-87 | 6732 | 1292.8 | 305.6 |
| ML-DSA-44-ES256 | 3882 | 698.5 | 208.6 |
| ML-DSA-65-ES256 | 5068 | 1049.9 | 279.1 |
| ML-DSA-44-Ed25519 | 3885 | 687.5 | 244.0 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|
| ecdsa | MLKEM768 | 520 | 214 | 1455 | 2446 |
| ecdsa | SecP256r1MLKEM768 | 632 | 320 | 1520 | 2511 |
| ecdsa | X25519 | 511 | 238 | 309 | 1389 |
| ecdsa | X25519MLKEM768 | 606 | 295 | 1487 | 2478 |
| mldsa44 | MLKEM768 | 704 | 856 | 1455 | 11995 |
| mldsa44 | SecP256r1MLKEM768 | 825 | 978 | 1520 | 12060 |
| mldsa44 | X25519 | 696 | 878 | 309 | 10939 |
| mldsa44 | X25519MLKEM768 | 790 | 954 | 1487 | 12027 |
| mldsa65 | MLKEM768 | 1195 | 1583 | 1455 | 15942 |
| mldsa65 | SecP256r1MLKEM768 | 1251 | 1628 | 1520 | 16007 |
| mldsa65 | X25519 | 920 | 1317 | 309 | 14886 |
| mldsa65 | X25519MLKEM768 | 1046 | 1396 | 1487 | 15974 |
| mldsa87 | MLKEM768 | 1587 | 1757 | 1455 | 21176 |
| mldsa87 | SecP256r1MLKEM768 | 1612 | 1795 | 1520 | 21241 |
| mldsa87 | X25519 | 1388 | 1631 | 309 | 20120 |
| mldsa87 | X25519MLKEM768 | 1587 | 1756 | 1487 | 21208 |
| rsa | MLKEM768 | 375 | 866 | 1455 | 3419 |
| rsa | SecP256r1MLKEM768 | 493 | 978 | 1520 | 3484 |
| rsa | X25519 | 363 | 886 | 309 | 2363 |
| rsa | X25519MLKEM768 | 457 | 944 | 1487 | 3451 |

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
| A | cold | 8.88 | +26% | 3.34/3.99/0.84 |
| A' | cold | 7.03 | +0% | 2.01/3.47/0.95 |
| B | cold | 7.89 | +12% | 2.20/3.87/1.04 |
| C | cold | 9.93 | +41% | 3.71/4.49/1.07 |
| D | cold | 10.54 | +50% | 3.94/4.76/1.20 |
| E | cold | 11.92 | +70% | 5.31/5.87/1.86 |
| F | cold | 15.61 | +122% | 7.38/7.57/2.44 |
| A | pooled | 6.16 | +45% | 2.65/1.98/0.16 |
| A' | pooled | 4.25 | +0% | 1.29/1.37/0.23 |
| B | pooled | 4.27 | +1% | 1.27/1.36/0.22 |
| C | pooled | 7.03 | +66% | 2.97/2.34/0.30 |
| D | pooled | 6.30 | +48% | 2.74/2.17/0.37 |
| E | pooled | 6.55 | +54% | 3.18/2.71/0.26 |
| F | pooled | 8.94 | +110% | 4.66/3.62/0.35 |
