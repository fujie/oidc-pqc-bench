# OIDC PQC benchmark: intel-celeron-n5095

- CPU: Intel(R) Celeron(R) N5095 @ 2.00GHz (4 logical, x86_64)
- OS: Linux-7.0.0-43-generic-x86_64-with-glibc2.43  container=False  virt=none
- cryptography 50.0.1 / OpenSSL 3.6.5 29 Sep 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-21T05:59:48+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 1498.9 | 52.6 |
| ES256 | 643 | 58.6 | 160.4 |
| Ed25519 | 643 | 74.6 | 234.3 |
| ML-DSA-44 | 3789 | 1355.9 | 279.1 |
| ML-DSA-65 | 4974 | 2197.5 | 421.4 |
| ML-DSA-87 | 6732 | 2728.3 | 649.9 |
| ML-DSA-44-ES256 | 3882 | 1565.2 | 444.7 |
| ML-DSA-65-ES256 | 5068 | 2168.1 | 589.6 |
| ML-DSA-44-Ed25519 | 3885 | 1413.3 | 517.0 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|
| ecdsa | MLKEM768 | 942 | 364 | 1455 | 2448 |
| ecdsa | SecP256r1MLKEM768 | 1139 | 556 | 1520 | 2514 |
| ecdsa | X25519 | 937 | 421 | 309 | 1393 |
| ecdsa | X25519MLKEM768 | 1104 | 522 | 1487 | 2480 |
| mldsa44 | MLKEM768 | 1350 | 1764 | 1455 | 11995 |
| mldsa44 | SecP256r1MLKEM768 | 1562 | 1957 | 1520 | 12060 |
| mldsa44 | X25519 | 1347 | 1836 | 309 | 10939 |
| mldsa44 | X25519MLKEM768 | 1516 | 1945 | 1487 | 12027 |
| mldsa65 | MLKEM768 | 1812 | 2648 | 1455 | 15942 |
| mldsa65 | SecP256r1MLKEM768 | 2035 | 2825 | 1520 | 16007 |
| mldsa65 | X25519 | 1812 | 2695 | 309 | 14886 |
| mldsa65 | X25519MLKEM768 | 1984 | 2784 | 1487 | 15974 |
| mldsa87 | MLKEM768 | 2530 | 3026 | 1455 | 21176 |
| mldsa87 | SecP256r1MLKEM768 | 2751 | 3232 | 1520 | 21241 |
| mldsa87 | X25519 | 2527 | 3048 | 309 | 20120 |
| mldsa87 | X25519MLKEM768 | 2691 | 3234 | 1487 | 21208 |
| rsa | MLKEM768 | 623 | 1813 | 1455 | 3419 |
| rsa | SecP256r1MLKEM768 | 830 | 2013 | 1520 | 3484 |
| rsa | X25519 | 618 | 1867 | 309 | 2363 |
| rsa | X25519MLKEM768 | 788 | 1973 | 1487 | 3451 |

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
| A | cold | 14.59 | +42% | 6.01/6.55/1.37 |
| A' | cold | 10.28 | +0% | 2.92/4.96/1.41 |
| B | cold | 11.51 | +12% | 3.22/5.54/1.57 |
| C | cold | 16.02 | +56% | 6.50/7.34/1.75 |
| D | cold | 17.15 | +67% | 6.81/7.65/1.97 |
| E | cold | 19.60 | +91% | 9.38/9.61/3.25 |
| F | cold | 27.79 | +170% | 13.82/13.27/4.43 |
| A | pooled | 10.48 | +68% | 5.25/3.66/0.29 |
| A' | pooled | 6.24 | +0% | 1.91/1.92/0.39 |
| B | pooled | 6.81 | +9% | 2.05/2.06/0.39 |
| C | pooled | 11.57 | +86% | 5.66/4.00/0.56 |
| D | pooled | 12.69 | +103% | 6.21/4.49/0.82 |
| E | pooled | 13.23 | +112% | 6.70/5.17/0.52 |
| F | pooled | 18.95 | +204% | 9.94/7.47/0.70 |
