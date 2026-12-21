"""Aggregate one run directory into summary.json (+ summary.md).
usage: python3 summarize.py <run_dir>"""
import json, os, sys, statistics as st, collections

D = sys.argv[1]
MSS, ICW = 1460, 10 * 1460
NETS = [("domestic_fixed", 20, 100), ("mobile", 60, 10), ("intercontinental", 150, 50)]


def load(name, default=None):
    p = os.path.join(D, name)
    return json.load(open(p)) if os.path.exists(p) else default


def main():
    env = load("env.json", {})
    jws = load("jws.json", [])
    # TLS: median per (cert, group) across repetitions
    tls_rows = collections.defaultdict(list)
    p = os.path.join(D, "tls_raw.jsonl")
    if os.path.exists(p):
        for line in open(p):
            if line.strip():
                r = json.loads(line); tls_rows[(r["cert"], r["group"])].append(r)
    tls = []
    for (cert, group), v in tls_rows.items():
        tls.append(dict(cert=cert, group=group, c2s=v[0]["c2s"], s2c=v[0]["s2c"], reps=len(v),
                        client_us=st.median(x["client_us"] for x in v),
                        server_us=st.median(x["server_us"] for x in v)))
    for t in tls:
        t["total_us"] = t["client_us"] + t["server_us"]
    # E2E: median across rounds per (id, keepalive)
    runs = load("e2e_runs.json", [])
    agg = collections.OrderedDict()
    for r in runs:
        agg.setdefault((r["id"], r["keepalive"]), []).append(r)
    e2e = []
    for (cid, ka), v in agg.items():
        m = dict(id=cid, name=v[0]["name"], jws=v[0]["jws"], cert=v[0]["cert"], group=v[0]["group"],
                 mode="pooled" if ka else "cold", rounds=len(v), logins_per_round=v[0]["n"])
        for f in ["login_ms_median", "login_ms_p95", "cpu_ms_per_login_op", "cpu_ms_per_login_rp", "cpu_ms_per_login_rs"]:
            vals = [x[f] for x in v]
            m[f] = st.median(vals); m[f + "_min"] = min(vals); m[f + "_max"] = max(vals)
        m["cpu_ms_total"] = m["cpu_ms_per_login_op"] + m["cpu_ms_per_login_rp"] + m["cpu_ms_per_login_rs"]
        for f in ["token_resp_bytes", "token_req_bytes", "at_bytes", "idt_bytes", "jwks_bytes"]:
            if f in v[0]: m[f] = v[0][f]
        e2e.append(m)
    for mode in ("cold", "pooled"):
        base = next((x for x in e2e if x["id"] == "A'" and x["mode"] == mode), None)
        for x in e2e:
            if base and x["mode"] == mode:
                x["login_vs_baseline_pct"] = 100 * (x["login_ms_median"] / base["login_ms_median"] - 1)
                x["cpu_vs_baseline_pct"] = 100 * (x["cpu_ms_total"] / base["cpu_ms_total"] - 1)
    # WAN model (front channel: 2 new connections per login)
    T = {(t["cert"], t["group"]): t for t in tls}
    wan = []
    base_ms = {}
    for cert, grp in [("ecdsa", "X25519"), ("ecdsa", "X25519MLKEM768"), ("mldsa44", "X25519MLKEM768"),
                      ("mldsa65", "X25519MLKEM768"), ("mldsa87", "X25519MLKEM768")]:
        t = T.get((cert, grp))
        if not t: continue
        extra = 1 if t["s2c"] > ICW else 0
        for net, rtt, mbps in NETS:
            ser = (t["c2s"] + t["s2c"]) * 8 / (mbps * 1e6) * 1e3
            per_login = 2 * ((2 + extra) * rtt + ser + t["total_us"] / 1e3)
            if (cert, grp) == ("ecdsa", "X25519"): base_ms[net] = per_login
            wan.append(dict(cert=cert, group=grp, net=net, rtt_ms=rtt, mbps=mbps, extra_rtt=extra,
                            per_login_ms=per_login, delta_ms=per_login - base_ms.get(net, per_login)))
    # Headline ratios (what is most comparable across machines)
    J = {r["alg"]: r for r in jws}
    def ratio(a, b, f):
        return J[a][f] / J[b][f] if a in J and b in J else None
    head = {
        "mldsa44_vs_es256_sign": ratio("ML-DSA-44", "ES256", "sign_us"),
        "mldsa44_vs_es256_verify": ratio("ML-DSA-44", "ES256", "verify_us"),
        "mldsa44_sign_us": J.get("ML-DSA-44", {}).get("sign_us"),
        "es256_sign_us": J.get("ES256", {}).get("sign_us"),
        "mldsa44_signs_per_sec_per_core": 1e6 / J["ML-DSA-44"]["sign_us"] if "ML-DSA-44" in J else None,
        "hs_ecdsa_x25519_us": T.get(("ecdsa", "X25519"), {}).get("total_us"),
        "hs_ecdsa_hybrid_us": T.get(("ecdsa", "X25519MLKEM768"), {}).get("total_us"),
        "hs_mldsa44_hybrid_us": T.get(("mldsa44", "X25519MLKEM768"), {}).get("total_us"),
        "hs_mldsa65_hybrid_us": T.get(("mldsa65", "X25519MLKEM768"), {}).get("total_us"),
    }
    for cid in ["B", "C", "D", "E", "F"]:
        x = next((x for x in e2e if x["id"] == cid and x["mode"] == "cold"), None)
        if x:
            head[f"e2e_cold_{cid}_vs_A'_pct"] = x.get("login_vs_baseline_pct")
            head[f"e2e_cold_{cid}_cpu_vs_A'_pct"] = x.get("cpu_vs_baseline_pct")
    summary = dict(env=env, headline=head, jws=jws, tls=tls, e2e=e2e, wan=wan)
    json.dump(summary, open(os.path.join(D, "summary.json"), "w"), indent=1, ensure_ascii=False)

    # Human-readable digest
    L = [f"# OIDC PQC benchmark: {env.get('label','')}", "",
         f"- CPU: {env.get('cpu_model','')} ({env.get('logical_cpus')} logical, {env.get('arch')})",
         f"- OS: {env.get('os','')}  container={env.get('in_container')}  virt={env.get('virtualization')}",
         f"- cryptography {env.get('cryptography',{}).get('version')} / {env.get('cryptography',{}).get('openssl')}; TLS: {env.get('tls_openssl')}",
         f"- mode: {env.get('mode')}  time: {env.get('timestamp')}", "", "## E1 JWS (median)", "",
         "| alg | ID Token B | sign us | verify us |", "|---|---|---|---|"]
    L += [f"| {r['alg']} | {r['id_token_bytes']} | {r['sign_us']:.1f} | {r['verify_us']:.1f} |" for r in jws]
    L += ["", "## E2 TLS 1.3 handshake (median)", "", "| cert | group | client us | server us | c2s B | s2c B |", "|---|---|---|---|---|---|"]
    L += [f"| {t['cert']} | {t['group']} | {t['client_us']:.0f} | {t['server_us']:.0f} | {t['c2s']} | {t['s2c']} |"
          for t in sorted(tls, key=lambda t: (t["cert"], t["group"]))]
    L += ["", "## E3 end-to-end login (median of rounds)", "", "| id | mode | login ms | vs A' | CPU ms (OP/RP/RS) |", "|---|---|---|---|---|"]
    L += [f"| {x['id']} | {x['mode']} | {x['login_ms_median']:.2f} | {x.get('login_vs_baseline_pct', 0):+.0f}% | "
          f"{x['cpu_ms_per_login_op']:.2f}/{x['cpu_ms_per_login_rp']:.2f}/{x['cpu_ms_per_login_rs']:.2f} |" for x in e2e]
    open(os.path.join(D, "summary.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
