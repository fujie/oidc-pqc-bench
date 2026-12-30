# OIDC PQC benchmark: wsl2-x86_64-8vcpu

- CPU: Intel(R) Core(TM) i5-8265U CPU @ 1.60GHz (8 logical, x86_64)
- OS: Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.43  container=False  virt=wsl
- cryptography 50.0.1 / OpenSSL 3.6.5 29 Sep 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-28T09:23:14+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 626.6 | 32.6 |
| ES256 | 643 | 37.2 | 84.7 |
| Ed25519 | 643 | 58.6 | 182.2 |
| ML-DSA-44 | 3789 | 1122.4 | 230.6 |
| ML-DSA-65 | 4974 | 1641.7 | 349.9 |
| ML-DSA-87 | 6732 | 2120.3 | 559.0 |
| ML-DSA-44-ES256 | 3882 | 1829.4 | 385.9 |
| ML-DSA-65-ES256 | 5068 | 1824.0 | 486.3 |
| ML-DSA-44-Ed25519 | 3885 | 1725.1 | 408.0 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|
| ecdsa | MLKEM768 | 684 | 295 | 1455 | 2449 |
| ecdsa | SecP256r1MLKEM768 | 1056 | 545 | 1520 | 2514 |
| ecdsa | X25519 | 728 | 354 | 309 | 1393 |
| ecdsa | X25519MLKEM768 | 762 | 388 | 1487 | 2482 |
| mldsa44 | MLKEM768 | 1252 | 1440 | 1455 | 11995 |
| mldsa44 | SecP256r1MLKEM768 | 1599 | 1758 | 1520 | 12060 |
| mldsa44 | X25519 | 1217 | 1478 | 309 | 10939 |
| mldsa44 | X25519MLKEM768 | 1213 | 1355 | 1487 | 12027 |
| mldsa65 | MLKEM768 | 1521 | 1974 | 1455 | 15942 |
| mldsa65 | SecP256r1MLKEM768 | 1512 | 1938 | 1520 | 16007 |
| mldsa65 | X25519 | 1431 | 1958 | 309 | 14886 |
| mldsa65 | X25519MLKEM768 | 1447 | 1849 | 1487 | 15974 |
| mldsa87 | MLKEM768 | 2224 | 2410 | 1455 | 21176 |
| mldsa87 | SecP256r1MLKEM768 | 1973 | 2144 | 1520 | 21241 |
| mldsa87 | X25519 | 1905 | 2106 | 309 | 20120 |
| mldsa87 | X25519MLKEM768 | 2030 | 2182 | 1487 | 21208 |
| rsa | MLKEM768 | 732 | 1366 | 1455 | 3419 |
| rsa | SecP256r1MLKEM768 | 1030 | 1701 | 1520 | 3484 |
| rsa | X25519 | 617 | 1276 | 309 | 2363 |
| rsa | X25519MLKEM768 | 865 | 1467 | 1487 | 3451 |

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
| A | cold | 14.82 | +54% | 3.50/7.08/1.21 |
| A' | cold | 9.60 | +0% | 1.77/4.60/0.87 |
| B | cold | 10.38 | +8% | 1.99/4.96/1.00 |
| C | cold | 13.70 | +43% | 3.64/6.89/1.27 |
| D | cold | 20.99 | +119% | 6.29/10.45/1.88 |
| E | cold | 18.58 | +93% | 6.47/9.55/2.44 |
| F | cold | 24.97 | +160% | 10.34/12.77/3.54 |
| A | pooled | 9.81 | +23% | 3.59/3.40/0.35 |
| A' | pooled | 7.99 | +0% | 2.11/2.86/0.48 |
| B | pooled | 6.89 | -14% | 1.78/2.34/0.38 |
| C | pooled | 10.01 | +25% | 3.75/3.38/0.47 |
| D | pooled | 10.99 | +38% | 4.65/4.23/0.76 |
| E | pooled | 10.95 | +37% | 4.70/4.31/0.47 |
| F | pooled | 14.25 | +78% | 6.71/5.75/0.59 |
