"""End-to-end OIDC Authorization Code flow benchmark (OP / RP / RS as separate processes).

Per login:
  browser -> OP  GET /authorize                     (TLS #1)  -> 302 with code
  browser -> RP  GET /callback?code                 (TLS #2)
     RP   -> OP  POST /token, private_key_jwt       (TLS #3 cold / pooled warm)
              OP verifies client assertion, signs ID Token + JWT access token
     RP   verifies ID Token
     RP   -> RS  GET /api, Bearer JWT AT            (TLS #4 cold / pooled warm)
              RS verifies access token
Crypto per login: 3 JWS signs + 3 JWS verifies, plus 2-4 TLS 1.3 full handshakes."""
import os, sys, time, json, secrets, hashlib, statistics, threading, multiprocessing as mp
from urllib.parse import urlencode, parse_qsl, urlsplit
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from jose_pq import *
from minihttps import Server, Client, server_ctx, client_ctx

CERTS = os.environ.get("CERTS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../tls/certs"))
ALG = {"RS256": RS256, "ES256": ES256, "EdDSA": Ed25519, "ML-DSA-44": MLDSA44, "ML-DSA-65": MLDSA65,
       "ML-DSA-87": MLDSA87,
       "ML-DSA-44-ES256": lambda: Composite(MLDSA44, ES256, "COMPSIG-MLDSA44-ECDSA-P256-SHA256"),
       "ML-DSA-65-ES256": lambda: Composite(MLDSA65, ES256, "COMPSIG-MLDSA65-ECDSA-P256-SHA512", hashlib.sha512)}


def now(): return int(time.time())


def run_op(port, cfg, op_key, rp_key, rs_port, cpu_conn):
    _cpu_responder(cpu_conn)
    codes = {}
    jwk = op_key.jwk(); jwk.update(kid="op1", use="sig")
    jwks = json.dumps({"keys": [jwk]}).encode()

    def h(meth, path, q, hdrs, body):
        if path == "/authorize":
            code = secrets.token_urlsafe(24)
            codes[code] = dict(nonce=q["nonce"], cid=q["client_id"], ru=q["redirect_uri"])
            return "302 Found", {"Location": f"{q['redirect_uri']}?{urlencode({'code': code, 'state': q['state']})}"}, b""
        if path == "/token":
            f = dict(parse_qsl(body.decode()))
            ca = verify_jws(rp_key, f["client_assertion"])          # private_key_jwt
            assert ca["sub"] == "rp1" and ca["exp"] > now()
            c = codes.pop(f["code"])
            at = sign_jws(op_key, {"iss": "https://op", "sub": "248289761001", "aud": "https://rs", "client_id": "rp1",
                                   "scope": "openid profile api", "iat": now(), "exp": now() + 300,
                                   "jti": secrets.token_urlsafe(12)}, "op1")
            ah = b64u(hashlib.sha256(at.encode()).digest()[:16])
            idt = sign_jws(op_key, {"iss": "https://op", "sub": "248289761001", "aud": "rp1", "nonce": c["nonce"],
                                    "iat": now(), "exp": now() + 300, "auth_time": now(), "at_hash": ah,
                                    "acr": "urn:mace:incommon:iap:silver", "amr": ["pwd", "otp"],
                                    "sid": secrets.token_hex(16), "name": "Jane Doe",
                                    "email": "janedoe@example.com", "email_verified": True}, "op1")
            return "200 OK", {"Content-Type": "application/json"}, json.dumps(
                {"access_token": at, "token_type": "Bearer", "expires_in": 300, "id_token": idt}).encode()
        if path == "/jwks":
            return "200 OK", {"Content-Type": "application/json"}, jwks
        return "404 Not Found", {}, b""
    Server(port, server_ctx(f"{CERTS}/{cfg['cert']}-chain.crt", f"{CERTS}/{cfg['cert']}-leaf.key", cfg["group"]), h).serve_forever()


def run_rp(port, cfg, op_key, rp_key, op_port, rs_port, keepalive, stats_q, cpu_conn):
    _cpu_responder(cpu_conn)
    cctx = client_ctx(f"{CERTS}/{cfg['cert']}-root.crt", cfg["group"])
    # one shared back-channel client pair (driver is sequential; lock keeps it safe)
    pool = {"op": Client(cctx, "127.0.0.1", op_port, keepalive), "rs": Client(cctx, "127.0.0.1", rs_port, keepalive)}
    lock = threading.Lock()
    def clients():
        return pool["op"], pool["rs"]
    # JWKS discovery (once; cached afterwards)
    st, _, jwks_body = Client(cctx, "127.0.0.1", op_port).request("GET", "/jwks")
    stats_q.put(("jwks_bytes", len(jwks_body)))

    def h(meth, path, q, hdrs, body):
        if path != "/callback": return "404 Not Found", {}, b""
        with lock:
            return _cb(q)

    def _cb(q):
        op, rs = clients()
        ca = sign_jws(rp_key, {"iss": "rp1", "sub": "rp1", "aud": "https://op/token", "jti": secrets.token_urlsafe(12),
                               "iat": now(), "exp": now() + 60}, "rp1")
        form = urlencode({"grant_type": "authorization_code", "code": q["code"], "redirect_uri": "https://rp/callback",
                          "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
                          "client_assertion": ca}).encode()
        st, _, tb = op.request("POST", "/token", {"Content-Type": "application/x-www-form-urlencoded"}, form)
        tr = json.loads(tb)
        idt = verify_jws(op_key, tr["id_token"])
        assert idt["aud"] == "rp1" and idt["exp"] > now()
        st, _, api = rs.request("GET", "/api", {"Authorization": f"Bearer {tr['access_token']}"})
        assert st == 200
        stats_q.put(("token_resp_bytes", len(tb), len(form), len(tr["access_token"]), len(tr["id_token"])))
        stats_q.put(("bc_handshakes", op.handshakes + rs.handshakes))
        return "200 OK", {"Content-Type": "text/html"}, b"<html>welcome " + idt["name"].encode() + b"</html>"
    Server(port, server_ctx(f"{CERTS}/{cfg['cert']}-chain.crt", f"{CERTS}/{cfg['cert']}-leaf.key", cfg["group"]), h).serve_forever()


def run_rs(port, cfg, op_key, cpu_conn):
    _cpu_responder(cpu_conn)
    def h(meth, path, q, hdrs, body):
        tok = hdrs.get("authorization", "")[7:]
        at = verify_jws(op_key, tok)
        assert at["aud"] == "https://rs" and at["exp"] > now()
        return "200 OK", {"Content-Type": "application/json"}, b'{"balance":100}'
    Server(port, server_ctx(f"{CERTS}/{cfg['cert']}-chain.crt", f"{CERTS}/{cfg['cert']}-leaf.key", cfg["group"]), h).serve_forever()


def _cpu_responder(conn):
    """Runs in each server process: answers CPU-time queries from the parent (portable, ns resolution)."""
    def loop():
        while True:
            try:
                conn.recv()
            except (EOFError, OSError):
                return
            conn.send(time.process_time())
    threading.Thread(target=loop, daemon=True).start()


def cpu_s(conn):
    """User+system CPU seconds of a server process, as reported by the process itself."""
    conn.send(1)
    return conn.recv()


def bench(cfg, n=300, keepalive=False, base=20000):
    op_key, rp_key = ALG[cfg["jws"]](), ALG[cfg["jws"]]()
    op_p, rp_p, rs_p = base, base + 1, base + 2
    q = mp.Queue()
    pipes = [mp.Pipe() for _ in range(3)]  # (parent, child) per server: op, rs, rp
    procs = [mp.Process(target=run_op, args=(op_p, cfg, op_key, rp_key, rs_p, pipes[0][1]), daemon=True),
             mp.Process(target=run_rs, args=(rs_p, cfg, op_key, pipes[1][1]), daemon=True)]
    for p in procs: p.start()
    time.sleep(0.6)
    rp = mp.Process(target=run_rp, args=(rp_p, cfg, op_key, rp_key, op_p, rs_p, keepalive, q, pipes[2][1]), daemon=True)
    rp.start(); procs.append(rp); time.sleep(0.6)
    bctx = client_ctx(f"{CERTS}/{cfg['cert']}-root.crt", cfg["group"])

    def login():
        t0 = time.perf_counter()
        st, h, _ = Client(bctx, "127.0.0.1", op_p).request(
            "GET", "/authorize?" + urlencode({"response_type": "code", "client_id": "rp1", "redirect_uri": f"https://rp/callback",
                                              "scope": "openid profile api", "state": secrets.token_urlsafe(8),
                                              "nonce": secrets.token_urlsafe(8)}))
        assert st == 302
        t1 = time.perf_counter()
        loc = urlsplit(h["location"])
        st, _, _ = Client(bctx, "127.0.0.1", rp_p).request("GET", "/callback?" + loc.query)
        assert st == 200, st
        t2 = time.perf_counter()
        return (t1 - t0) * 1e3, (t2 - t1) * 1e3, (t2 - t0) * 1e3

    for _ in range(20): login()  # warm-up (also establishes pooled back-channel connections)
    c0 = {p.pid: cpu_s(pc) for p, (pc, _) in zip(procs, pipes)}
    lat = [login() for _ in range(n)]
    c1 = {p.pid: cpu_s(pc) for p, (pc, _) in zip(procs, pipes)}
    for p in procs: p.terminate()
    extra = {}
    while not q.empty():
        m = q.get()
        if m[0] == "jwks_bytes": extra["jwks_bytes"] = m[1]
        elif m[0] == "bc_handshakes": extra["backchannel_handshakes_total"] = m[1]
        else: extra.update(token_resp_bytes=m[1], token_req_bytes=m[2], at_bytes=m[3], idt_bytes=m[4])
    tot = sorted(x[2] for x in lat)
    names = ["op", "rs", "rp"]
    return dict(cfg, keepalive=keepalive, n=n,
                login_ms_median=statistics.median(tot), login_ms_p95=tot[int(0.95 * n)],
                login_ms_mean=statistics.mean(tot),
                authorize_ms_median=statistics.median(x[0] for x in lat),
                callback_ms_median=statistics.median(x[1] for x in lat),
                **{f"cpu_ms_per_login_{nm}": (c1[p.pid] - c0[p.pid]) * 1e3 / n for nm, p in zip(names, procs)},
                **extra)


CONFIGS = [
    dict(name="A. Current (RS256 / ECDSA cert / X25519)", jws="RS256", cert="ecdsa", group="X25519"),
    dict(name="A'. Current (ES256 / ECDSA cert / X25519)", jws="ES256", cert="ecdsa", group="X25519"),
    dict(name="B. PQ key exchange only (ES256 / ECDSA / X25519MLKEM768)", jws="ES256", cert="ecdsa", group="X25519MLKEM768"),
    dict(name="C. PQ tokens (ML-DSA-44 / ECDSA / X25519MLKEM768)", jws="ML-DSA-44", cert="ecdsa", group="X25519MLKEM768"),
    dict(name="D. Composite tokens (ML-DSA-44-ES256 / ECDSA / X25519MLKEM768)", jws="ML-DSA-44-ES256", cert="ecdsa", group="X25519MLKEM768"),
    dict(name="E. Full PQ (ML-DSA-44 / ML-DSA-44 cert / X25519MLKEM768)", jws="ML-DSA-44", cert="mldsa44", group="X25519MLKEM768"),
    dict(name="F. Full PQ, higher strength (ML-DSA-65 / ML-DSA-65 cert / X25519MLKEM768)", jws="ML-DSA-65", cert="mldsa65", group="X25519MLKEM768"),
]

if __name__ == "__main__":
    # usage: python3 oidc_e2e.py [logins_per_run=500] [rounds=3]   (env OUT = output dir)
    mp.set_start_method("fork")
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    outdir = os.environ.get("OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../out"))
    os.makedirs(outdir, exist_ok=True)
    runs, base = [], int(os.environ.get("PORT_BASE", "30000"))
    for rnd in range(rounds):
        for ka in (False, True):
            for c in CONFIGS:
                base += 10
                r = bench(c, n, ka, base)
                r.update(round=rnd, id=c["name"].split(" ")[0].rstrip("."))
                runs.append(r)
                print(f"round {rnd+1}/{rounds} {'pooled' if ka else 'cold  '} {r['id']:3s} "
                      f"login={r['login_ms_median']:.2f}ms cpu(op/rp/rs)={r['cpu_ms_per_login_op']:.2f}/"
                      f"{r['cpu_ms_per_login_rp']:.2f}/{r['cpu_ms_per_login_rs']:.2f}", flush=True)
    json.dump(runs, open(os.path.join(outdir, "e2e_runs.json"), "w"), indent=1, ensure_ascii=False)
