import time, json, statistics, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from jose_pq import *

ID_TOKEN = {
    "iss": "https://op.example.com", "sub": "248289761001", "aud": "s6BhdRkqt3",
    "nonce": "n-0S6_WzA2Mj", "exp": 1767225600, "iat": 1767222000, "auth_time": 1767221990,
    "acr": "urn:mace:incommon:iap:silver", "amr": ["pwd", "otp"], "azp": "s6BhdRkqt3",
    "at_hash": "77QmUPtjPfzWtF2AnpK9RQ", "sid": "08a5019c-17e1-4977-8f42-65a12843ea02",
    "name": "Jane Doe", "email": "janedoe@example.com", "email_verified": True,
}


def timeit(fn, min_time=1.0, repeats=7):
    """Return per-op time samples (us) from `repeats` batches each lasting ~min_time/repeats."""
    n = 1
    while True:  # calibrate
        t = time.perf_counter(); [fn() for _ in range(n)]; dt = time.perf_counter() - t
        if dt > 0.05: break
        n *= 2
    per_batch = max(1, int(n * (min_time / repeats) / dt))
    out = []
    for _ in range(repeats):
        t = time.perf_counter_ns(); [fn() for _ in range(per_batch)]
        out.append((time.perf_counter_ns() - t) / per_batch / 1000)
    return out


def main():
    results = []
    msg = b"x" * 600  # approx signing-input length of a typical ID token
    for a in all_algs():
        cls = type(a)
        tok = sign_jws(a, ID_TOKEN)
        jwk = a.jwk(); jwk.update({"kid": "k1", "use": "sig"})
        jwks = json.dumps({"keys": [jwk]}, separators=(",", ":"))
        kg = timeit((lambda: cls()) if not isinstance(a, Composite) else
                    (lambda: Composite(type(a.pq), type(a.trad), a.label.decode(), a.ph)), 1.0, 5)
        s = timeit(lambda: a.sign(msg))
        v_sig = a.sign(msg)
        v = timeit(lambda: a.verify(v_sig, msg))
        js = timeit(lambda: sign_jws(a, ID_TOKEN))
        jv = timeit(lambda: verify_jws(a, tok))
        r = dict(alg=a.name, jws_alg=jws_alg(a), sig_bytes=len(v_sig),
                 id_token_bytes=len(tok), jwks_bytes=len(jwks),
                 keygen_us=statistics.median(kg), sign_us=statistics.median(s),
                 verify_us=statistics.median(v), jws_sign_us=statistics.median(js),
                 jws_verify_us=statistics.median(jv),
                 sign_us_stdev=statistics.stdev(s), verify_us_stdev=statistics.stdev(v))
        results.append(r)
        print(f"{r['alg']:22s} sig={r['sig_bytes']:5d}B tok={r['id_token_bytes']:5d}B jwks={r['jwks_bytes']:5d}B "
              f"kg={r['keygen_us']:9.1f} sign={r['sign_us']:8.1f} verify={r['verify_us']:8.1f} "
              f"jws_s={r['jws_sign_us']:8.1f} jws_v={r['jws_verify_us']:8.1f} us", flush=True)
    out = os.environ.get("OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")); os.makedirs(out, exist_ok=True)
    json.dump(results, open(os.path.join(out, "jws.json"), "w"), indent=1)
    open(os.path.join(out, "sample_tokens.txt"), "w").write(
        "\n\n".join(f"# {a.name}\n{sign_jws(a, ID_TOKEN)}" for a in all_algs()[:4]))


if __name__ == "__main__":
    main()
