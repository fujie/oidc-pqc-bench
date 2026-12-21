"""Compare benchmark results from several machines.
usage: python3 tools/compare.py <run_dir_or_tar.gz> [...] [-o compare]
Writes <o>.html (self-contained report) and <o>.csv (headline metrics, one row per run)."""
import json, os, sys, csv, tarfile, tempfile, html, argparse, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))


def load_run(path, tmp):
    if path.endswith((".tar.gz", ".tgz")):
        with tarfile.open(path) as t:
            members = [m for m in t.getmembers() if m.isfile() and not m.name.startswith(("/", "..")) and ".." not in m.name]
            t.extractall(tmp, members=members)
        name = os.path.basename(path).rsplit(".tar", 1)[0]
        path = os.path.join(tmp, name)
    s = os.path.join(path, "summary.json")
    if not os.path.exists(s):
        subprocess.run([sys.executable, os.path.join(HERE, "summarize.py"), path], check=True, capture_output=True)
    return json.load(open(s))


def fmt(v, nd=1, pct=False):
    if v is None: return "–"
    return f"{v:+.{nd}f}%" if pct else f"{v:,.{nd}f}"


def bar_table(title, unit, rows, cols, getter, nd=1, note=""):
    """rows: list of (label, run); cols: list of (col_label, key). Draws a value + proportional bar per cell."""
    vals = [getter(r, k) for _, r in rows for _, k in cols]
    vmax = max([v for v in vals if v is not None] or [1])
    h = [f"<h3>{html.escape(title)}</h3>"]
    if note: h.append(f"<p class='note'>{html.escape(note)}</p>")
    h.append("<table><tr><th>Environment</th>" + "".join(f"<th>{html.escape(c)}</th>" for c, _ in cols) + "</tr>")
    for lab, r in rows:
        h.append(f"<tr><td class='lab'>{html.escape(lab)}</td>")
        for _, k in cols:
            v = getter(r, k)
            w = 0 if v is None else max(1, int(100 * v / vmax))
            h.append(f"<td><div class='cell'><span class='bar' style='width:{w}%'></span><span class='v'>{fmt(v, nd)}{unit}</span></div></td>")
        h.append("</tr>")
    h.append("</table>")
    return "\n".join(h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("-o", "--out", default="compare")
    a = ap.parse_args()
    tmp = tempfile.mkdtemp()
    runs = [load_run(p, tmp) for p in a.runs]
    labels = []
    for r in runs:
        e = r["env"]; lab = e.get("label", "?")
        if e.get("instance_type"): lab += f" ({e['instance_type']})"
        if e.get("mode") == "quick": lab += " [quick]"
        labels.append(lab)
    rows = list(zip(labels, runs))

    # ---- CSV of headline metrics ----
    keys = sorted({k for r in runs for k in r["headline"]})
    with open(a.out + ".csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["label", "instance_type", "cpu_model", "arch", "logical_cpus", "cryptography_openssl", "tls_openssl", "mode"] + keys)
        for lab, r in rows:
            e = r["env"]
            w.writerow([e.get("label"), e.get("instance_type"), e.get("cpu_model"), e.get("arch"), e.get("logical_cpus"),
                        e.get("cryptography", {}).get("openssl"), e.get("tls_openssl"), e.get("mode")] +
                       [r["headline"].get(k) for k in keys])

    # ---- HTML ----
    J = lambda r, alg, f: next((x[f] for x in r["jws"] if x["alg"] == alg), None)
    T = lambda r, cert, grp: next((x["total_us"] for x in r["tls"] if x["cert"] == cert and x["group"] == grp), None)
    E = lambda r, cid, mode, f: next((x.get(f) for x in r["e2e"] if x["id"] == cid and x["mode"] == mode), None)
    parts = ["<!DOCTYPE html><html lang='ja'><head><meta charset='utf-8'><title>OIDC PQC benchmark comparison</title><style>",
             "body{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;max-width:1100px;margin:24px auto;padding:0 16px;color:#222}",
             "h1{font-size:22px}h2{font-size:18px;margin-top:32px;border-bottom:1px solid #ddd;padding-bottom:4px}h3{font-size:15px;margin-top:20px}",
             "table{border-collapse:collapse;width:100%;font-size:13px;margin:8px 0}th,td{border-bottom:1px solid #eee;padding:5px 8px;text-align:left;vertical-align:middle}",
             "th{background:#fafafa;font-weight:600}.lab{white-space:nowrap;font-weight:500}.note{color:#666;font-size:13px;margin:2px 0}",
             ".cell{position:relative;height:18px;min-width:90px}.bar{position:absolute;left:0;top:3px;height:12px;background:#c9d6ea;border-radius:2px}",
             ".v{position:relative;padding-left:4px;font-variant-numeric:tabular-nums}.env td{font-size:12px}",
             "</style></head><body>",
             "<h1>OIDC PQC benchmark — cross-environment comparison</h1>",
             f"<p class='note'>{len(runs)} runs. Lower is better for all time metrics. Ratios and % differences are the most comparable figures across machines; absolute times depend on CPU and virtualization.</p>",
             "<h2>Environments</h2><table class='env'><tr><th>Label</th><th>CPU</th><th>Arch</th><th>vCPU</th><th>Mem GB</th><th>Virt / container</th><th>cryptography (OpenSSL)</th><th>TLS OpenSSL</th><th>Python</th><th>Pinned toolchain</th><th>Compiler</th><th>Mode</th><th>Time (UTC)</th></tr>"]
    for lab, r in rows:
        e = r["env"]
        parts.append("<tr>" + "".join(f"<td>{html.escape(str(x))}</td>" for x in [
            lab, e.get("cpu_model", ""), e.get("arch", ""), e.get("logical_cpus", ""), e.get("mem_gb", ""),
            f"{e.get('virtualization') or '-'} / {'docker' if e.get('in_container') else 'native'}",
            f"{e.get('cryptography', {}).get('version', '')} ({e.get('cryptography', {}).get('openssl', '')})"
            + (" ⚠ OpenSSL built without -O" if e.get('cryptography', {}).get('openssl_cflags') and " -O" not in e['cryptography']['openssl_cflags'] else ""),
            e.get("tls_openssl", "").split(" (Library")[0], e.get("python", ""),
            {True: "yes", False: "NO (versions differ)", None: "unknown"}[e.get("pinned_ok")],
            (e.get("toolchain") or {}).get("compiler", ""), e.get("mode", ""), e.get("timestamp", "")]) + "</tr>")
    parts.append("</table>")

    parts.append("<h2>Headline ratios</h2><table><tr><th>Environment</th><th>ML-DSA-44 sign ÷ ES256</th><th>ML-DSA-44 verify ÷ ES256</th>"
                 "<th>ML-DSA-44 signs/s/core</th><th>E2E cold: B vs A′</th><th>E2E cold: E vs A′</th><th>E2E cold: F vs A′</th><th>E2E CPU: E vs A′</th></tr>")
    kq = lambda cid, cpu=False: f"e2e_cold_{cid}_{'cpu_' if cpu else ''}vs_A'_pct"
    for lab, r in rows:
        h = r["headline"]
        parts.append(f"<tr><td class='lab'>{html.escape(lab)}</td><td>{fmt(h.get('mldsa44_vs_es256_sign'))}×</td>"
                     f"<td>{fmt(h.get('mldsa44_vs_es256_verify'), 2)}×</td><td>{fmt(h.get('mldsa44_signs_per_sec_per_core'), 0)}</td>"
                     f"<td>{fmt(h.get(kq('B')), 0, True)}</td><td>{fmt(h.get(kq('E')), 0, True)}</td>"
                     f"<td>{fmt(h.get(kq('F')), 0, True)}</td><td>{fmt(h.get(kq('E', True)), 0, True)}</td></tr>")
    parts.append("</table>")

    algs = ["ES256", "EdDSA", "RS256", "ML-DSA-44", "ML-DSA-65", "ML-DSA-87", "ML-DSA-44-ES256"]
    algmap = {"EdDSA": "Ed25519"}
    parts.append("<h2>E1. JWS primitives</h2>")
    parts.append(bar_table("Sign time", " µs", rows, [(x, algmap.get(x, x)) for x in algs], lambda r, k: J(r, k, "sign_us")))
    parts.append(bar_table("Verify time", " µs", rows, [(x, algmap.get(x, x)) for x in algs], lambda r, k: J(r, k, "verify_us")))

    parts.append("<h2>E2. TLS 1.3 full handshake (client + server CPU)</h2>")
    combos = [("ECDSA/X25519", ("ecdsa", "X25519")), ("ECDSA/X25519MLKEM768", ("ecdsa", "X25519MLKEM768")),
              ("RSA/X25519", ("rsa", "X25519")), ("ML-DSA-44/hybrid", ("mldsa44", "X25519MLKEM768")),
              ("ML-DSA-65/hybrid", ("mldsa65", "X25519MLKEM768")), ("ML-DSA-87/hybrid", ("mldsa87", "X25519MLKEM768"))]
    parts.append(bar_table("Handshake CPU", " µs", rows, combos, lambda r, k: T(r, *k), nd=0,
                           note="Bytes on the wire do not depend on the machine; see summary.md of any run."))

    ids = ["A", "A'", "B", "C", "D", "E", "F"]
    parts.append("<h2>E3. End-to-end Authorization Code flow</h2>")
    parts.append("<p class='note'>A: RS256 · A′: ES256 (baseline) · B: PQ key agreement only · C: ML-DSA-44 tokens · D: ML-DSA-44-ES256 composite tokens · E: full PQ ML-DSA-44 · F: full PQ ML-DSA-65</p>")
    for mode, desc in [("cold", "all connections new (4 TLS handshakes per login)"), ("pooled", "pooled back channel (2 TLS handshakes per login)")]:
        parts.append(bar_table(f"Login latency, {desc}", " ms", rows, [(i, i) for i in ids], lambda r, k, m=mode: E(r, k, m, "login_ms_median"), nd=2))
    parts.append(bar_table("Total CPU per login (OP+RP+RS), cold", " ms", rows, [(i, i) for i in ids], lambda r, k: E(r, k, "cold", "cpu_ms_total"), nd=2))
    parts.append("</body></html>")
    open(a.out + ".html", "w").write("\n".join(parts))
    print(f"wrote {a.out}.html and {a.out}.csv ({len(runs)} runs)")


if __name__ == "__main__":
    main()
