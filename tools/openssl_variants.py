#!/usr/bin/env python3
"""ML-DSA-44 and ES256 with 'openssl speed' for several builds of the same OpenSSL source.
Usage: openssl_variants.py ROUNDS OUT.json name=prefix[:noavx512] ..."""
import json, os, re, statistics as S, subprocess, sys
MASK = ":~0xD0230000"  # clears AVX512F/DQ/IFMA/CD/BW/VL (CPUID leaf 7, EBX)
rounds, out = int(sys.argv[1]), sys.argv[2]
variants = []
for a in sys.argv[3:]:
    name, p = a.split("="); p, _, opt = p.partition(":"); variants.append((name, p, opt))
runs = []; info = {}
for r in range(rounds):
    for name, p, opt in variants:
        env = dict(os.environ, LD_LIBRARY_PATH=p + "/lib")
        if opt == "noavx512": env["OPENSSL_ia32cap"] = MASK
        t = subprocess.run(["taskset", "-c", "1", p + "/bin/openssl", "speed", "-seconds", "1", "ML-DSA-44", "ecdsap256"],
                           env=env, capture_output=True, text=True).stdout
        a = re.search(r"nistp256\)\s+\S+\s+\S+\s+([\d.]+)\s+([\d.]+)", t)
        b = re.search(r"ML-DSA-44 (?:\S+s ){3}\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)", t)
        runs.append(dict(variant=name, round=r, es256_sign_us=1e6/float(a[1]), es256_verify_us=1e6/float(a[2]),
                         mldsa44_sign_us=1e6/float(b[2]), mldsa44_verify_us=1e6/float(b[3])))
        info[name] = dict(compiler=re.search(r"compiler: (\S+)", t)[1], ia32cap=re.search(r"ia32cap=(\S+)", t)[1])
med = {n: {k: round(S.median(x[k] for x in runs if x["variant"] == n), 1) for k in runs[0] if k.endswith("_us")} for n, _, _ in variants}
cpu = [l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")][0]
json.dump(dict(cpu=cpu, openssl="3.6.5", rounds=rounds, variants=info, medians=med, runs=runs), open(out, "w"), indent=1)
print(json.dumps(med, indent=1))
