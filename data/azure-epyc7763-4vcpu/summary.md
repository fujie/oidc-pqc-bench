# OIDC PQC benchmark: azure-epyc7763-4vcpu

- CPU: AMD EPYC 7763 64-Core Processor (4 logical, x86_64)
- OS: Linux-7.0.0-1020-azure-x86_64-with-glibc2.39  container=False  virt=microsoft
- cryptography 50.0.1 / OpenSSL 3.6.5 29 Sep 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-23T03:47:24+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 665.8 | 24.4 |
| ES256 | 643 | 30.2 | 74.8 |
| Ed25519 | 643 | 37.2 | 112.5 |
| ML-DSA-44 | 3789 | 673.7 | 128.2 |
| ML-DSA-65 | 4974 | 1109.1 | 197.0 |
| ML-DSA-87 | 6732 | 1263.9 | 305.1 |
| ML-DSA-44-ES256 | 3882 | 692.2 | 207.5 |
| ML-DSA-65-ES256 | 5068 | 1108.8 | 278.6 |
| ML-DSA-44-Ed25519 | 3885 | 680.2 | 242.8 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|
| ecdsa | MLKEM768 | 520 | 213 | 1455 | 2446 |
| ecdsa | SecP256r1MLKEM768 | 632 | 322 | 1520 | 2511 |
| ecdsa | X25519 | 509 | 236 | 309 | 1390 |
| ecdsa | X25519MLKEM768 | 605 | 295 | 1487 | 2478 |
| mldsa44 | MLKEM768 | 703 | 836 | 1455 | 11995 |
| mldsa44 | SecP256r1MLKEM768 | 822 | 969 | 1520 | 12060 |
| mldsa44 | X25519 | 693 | 886 | 309 | 10939 |
| mldsa44 | X25519MLKEM768 | 787 | 923 | 1487 | 12027 |
| mldsa65 | MLKEM768 | 923 | 1253 | 1455 | 15942 |
| mldsa65 | SecP256r1MLKEM768 | 1049 | 1380 | 1520 | 16007 |
| mldsa65 | X25519 | 917 | 1278 | 309 | 14886 |
| mldsa65 | X25519MLKEM768 | 1009 | 1366 | 1487 | 15974 |
| mldsa87 | MLKEM768 | 1268 | 1454 | 1455 | 21176 |
| mldsa87 | SecP256r1MLKEM768 | 1389 | 1567 | 1520 | 21241 |
| mldsa87 | X25519 | 1261 | 1476 | 309 | 20120 |
| mldsa87 | X25519MLKEM768 | 1352 | 1514 | 1487 | 21208 |
| rsa | MLKEM768 | 371 | 860 | 1455 | 3419 |
| rsa | SecP256r1MLKEM768 | 491 | 973 | 1520 | 3484 |
| rsa | X25519 | 361 | 882 | 309 | 2363 |
| rsa | X25519MLKEM768 | 458 | 943 | 1487 | 3451 |

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
| A | cold | 7.61 | +30% | 2.97/3.55/0.77 |
| A' | cold | 5.85 | +0% | 1.73/2.94/0.82 |
| B | cold | 6.40 | +10% | 1.87/3.21/0.89 |
| C | cold | 8.49 | +45% | 3.23/3.95/0.94 |
| D | cold | 8.86 | +52% | 3.42/4.11/1.07 |
| E | cold | 9.89 | +69% | 4.60/4.90/1.63 |
| F | cold | 13.30 | +127% | 6.31/6.41/2.15 |
| A | pooled | 5.29 | +51% | 2.35/1.81/0.15 |
| A' | pooled | 3.51 | +0% | 1.09/1.19/0.20 |
| B | pooled | 3.84 | +9% | 1.16/1.26/0.20 |
| C | pooled | 5.81 | +65% | 2.46/2.00/0.26 |
| D | pooled | 6.32 | +80% | 2.70/2.16/0.37 |
| E | pooled | 6.62 | +88% | 3.22/2.73/0.26 |
| F | pooled | 9.05 | +158% | 4.60/3.69/0.36 |
