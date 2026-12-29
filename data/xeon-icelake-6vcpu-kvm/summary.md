# OIDC PQC benchmark: xeon-icelake-6vcpu-kvm

- CPU: Intel Xeon Processor (Icelake) (6 logical, x86_64)
- OS: Linux-6.16.8+kali-amd64-x86_64-with-glibc2.43  container=False  virt=kvm
- cryptography 50.0.1 / OpenSSL 3.6.5 29 Sep 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-28T09:48:36+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 840.2 | 34.5 |
| ES256 | 643 | 39.2 | 101.0 |
| Ed25519 | 643 | 49.5 | 159.9 |
| ML-DSA-44 | 3789 | 844.6 | 173.8 |
| ML-DSA-65 | 4974 | 1493.0 | 276.5 |
| ML-DSA-87 | 6732 | 1557.1 | 414.2 |
| ML-DSA-44-ES256 | 3882 | 954.5 | 282.7 |
| ML-DSA-65-ES256 | 5068 | 1448.6 | 338.6 |
| ML-DSA-44-Ed25519 | 3885 | 940.0 | 319.6 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|
| ecdsa | MLKEM768 | 699 | 285 | 1455 | 2449 |
| ecdsa | SecP256r1MLKEM768 | 816 | 408 | 1520 | 2514 |
| ecdsa | X25519 | 644 | 297 | 309 | 1393 |
| ecdsa | X25519MLKEM768 | 772 | 373 | 1487 | 2481 |
| mldsa44 | MLKEM768 | 989 | 1178 | 1455 | 11995 |
| mldsa44 | SecP256r1MLKEM768 | 1138 | 1330 | 1520 | 12060 |
| mldsa44 | X25519 | 1005 | 1230 | 309 | 10939 |
| mldsa44 | X25519MLKEM768 | 1138 | 1300 | 1487 | 12027 |
| mldsa65 | MLKEM768 | 1313 | 1726 | 1455 | 15942 |
| mldsa65 | SecP256r1MLKEM768 | 1521 | 1888 | 1520 | 16007 |
| mldsa65 | X25519 | 1308 | 1720 | 309 | 14886 |
| mldsa65 | X25519MLKEM768 | 1487 | 1866 | 1487 | 15974 |
| mldsa87 | MLKEM768 | 1806 | 1981 | 1455 | 21176 |
| mldsa87 | SecP256r1MLKEM768 | 1934 | 2121 | 1520 | 21241 |
| mldsa87 | X25519 | 1809 | 2031 | 309 | 20120 |
| mldsa87 | X25519MLKEM768 | 1876 | 2021 | 1487 | 21208 |
| rsa | MLKEM768 | 504 | 1086 | 1455 | 3419 |
| rsa | SecP256r1MLKEM768 | 655 | 1235 | 1520 | 3484 |
| rsa | X25519 | 508 | 1170 | 309 | 2363 |
| rsa | X25519MLKEM768 | 649 | 1260 | 1487 | 3451 |

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
| A | cold | 12.58 | +25% | 4.77/5.61/1.44 |
| A' | cold | 10.05 | +0% | 3.04/4.67/1.46 |
| B | cold | 10.44 | +4% | 3.18/4.96/1.55 |
| C | cold | 13.72 | +36% | 5.33/6.21/1.70 |
| D | cold | 15.15 | +51% | 5.77/6.81/1.93 |
| E | cold | 16.40 | +63% | 7.35/8.18/2.74 |
| F | cold | 21.39 | +113% | 10.11/10.34/3.55 |
| A | pooled | 8.50 | +39% | 3.58/2.94/0.31 |
| A' | pooled | 6.10 | +0% | 1.93/2.12/0.42 |
| B | pooled | 6.36 | +4% | 2.06/2.19/0.42 |
| C | pooled | 9.83 | +61% | 4.17/3.39/0.52 |
| D | pooled | 11.00 | +80% | 4.61/3.87/0.72 |
| E | pooled | 10.70 | +75% | 4.98/4.26/0.50 |
| F | pooled | 14.13 | +132% | 6.95/5.65/0.62 |
