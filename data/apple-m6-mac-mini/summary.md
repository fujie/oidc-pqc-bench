# OIDC PQC benchmark: apple-m6-mac-mini

- CPU: Apple M6 (12 logical, arm64)
- OS: macOS-27.2.1-arm64-arm-64bit-Mach-O  container=False  virt=
- cryptography 50.0.1 / OpenSSL 3.6.5 29 Sep 2026; TLS: OpenSSL 3.6.5 29 Sep 2026 (Library: OpenSSL 3.6.5 29 Sep 2026)
- mode: full  time: 2026-12-21T05:49:39+00:00

## E1 JWS (median)

| alg | ID Token B | sign us | verify us |
|---|---|---|---|
| RS256 | 899 | 273.3 | 8.7 |
| ES256 | 643 | 10.7 | 28.7 |
| Ed25519 | 643 | 11.9 | 30.2 |
| ML-DSA-44 | 3789 | 178.8 | 36.2 |
| ML-DSA-65 | 4974 | 292.2 | 55.5 |
| ML-DSA-87 | 6732 | 340.4 | 88.2 |
| ML-DSA-44-ES256 | 3882 | 195.8 | 65.4 |
| ML-DSA-65-ES256 | 5068 | 300.8 | 84.8 |
| ML-DSA-44-Ed25519 | 3885 | 191.6 | 66.5 |

## E2 TLS 1.3 handshake (median)

| cert | group | client us | server us | c2s B | s2c B |
|---|---|---|---|---|---|
| ecdsa | MLKEM768 | 160 | 57 | 1455 | 2447 |
| ecdsa | SecP256r1MLKEM768 | 194 | 92 | 1520 | 2511 |
| ecdsa | X25519 | 158 | 66 | 309 | 1391 |
| ecdsa | X25519MLKEM768 | 185 | 83 | 1487 | 2478 |
| mldsa44 | MLKEM768 | 192 | 233 | 1455 | 11995 |
| mldsa44 | SecP256r1MLKEM768 | 228 | 270 | 1520 | 12060 |
| mldsa44 | X25519 | 192 | 245 | 309 | 10939 |
| mldsa44 | X25519MLKEM768 | 219 | 261 | 1487 | 12027 |
| mldsa65 | MLKEM768 | 256 | 351 | 1455 | 15942 |
| mldsa65 | SecP256r1MLKEM768 | 292 | 380 | 1520 | 16007 |
| mldsa65 | X25519 | 256 | 358 | 309 | 14886 |
| mldsa65 | X25519MLKEM768 | 282 | 375 | 1487 | 15974 |
| mldsa87 | MLKEM768 | 360 | 402 | 1455 | 21176 |
| mldsa87 | SecP256r1MLKEM768 | 396 | 430 | 1520 | 21241 |
| mldsa87 | X25519 | 360 | 410 | 309 | 20120 |
| mldsa87 | X25519MLKEM768 | 386 | 429 | 1487 | 21208 |
| rsa | MLKEM768 | 104 | 320 | 1455 | 3419 |
| rsa | SecP256r1MLKEM768 | 139 | 355 | 1520 | 3484 |
| rsa | X25519 | 104 | 329 | 309 | 2363 |
| rsa | X25519MLKEM768 | 130 | 346 | 1487 | 3451 |

## E3 end-to-end login (median of rounds)

| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |
|---|---|---|---|---|
| A | cold | 2.81 | +66% | 0.93/1.04/0.18 |
| A' | cold | 1.69 | +0% | 0.41/0.76/0.19 |
| B | cold | 2.29 | +35% | 0.45/0.85/0.21 |
| C | cold | 2.85 | +69% | 0.82/1.07/0.24 |
| D | cold | 3.01 | +78% | 0.90/1.12/0.27 |
| E | cold | 3.21 | +90% | 1.20/1.34/0.42 |
| F | cold | 4.14 | +145% | 1.68/1.72/0.56 |
| A | pooled | 1.99 | +99% | 0.79/0.54/0.04 |
| A' | pooled | 1.00 | +0% | 0.27/0.28/0.05 |
| B | pooled | 1.27 | +27% | 0.29/0.30/0.06 |
| C | pooled | 1.93 | +93% | 0.67/0.53/0.07 |
| D | pooled | 2.07 | +107% | 0.73/0.58/0.10 |
| E | pooled | 2.10 | +109% | 0.84/0.71/0.07 |
| F | pooled | 2.70 | +169% | 1.21/0.94/0.09 |
