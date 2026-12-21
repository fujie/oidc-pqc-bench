"""Minimal JWS (compact) implementation covering classical, ML-DSA (RFC 9964)
and PQ/T composite (draft-ietf-jose-pq-composite-sigs-06 style) algorithms.
All primitives come from pyca/cryptography (bundled OpenSSL 4.0.x)."""
import base64, json, hashlib
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, ec, ed25519, padding, mldsa
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature, encode_dss_signature
from cryptography.hazmat.primitives import serialization as ser


def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _int_b64(n: int) -> str:
    return b64u(n.to_bytes((n.bit_length() + 7) // 8, "big"))


def _raw(pk):
    return pk.public_bytes(ser.Encoding.Raw, ser.PublicFormat.Raw)


# ---------- component algorithms ----------
class RS256:
    name = "RS256"
    def __init__(self):
        self.sk = rsa.generate_private_key(65537, 2048); self.pk = self.sk.public_key()
    def sign(self, m): return self.sk.sign(m, padding.PKCS1v15(), hashes.SHA256())
    def verify(self, s, m): self.pk.verify(s, m, padding.PKCS1v15(), hashes.SHA256())
    def jwk(self):
        n = self.pk.public_numbers(); return {"kty": "RSA", "n": _int_b64(n.n), "e": _int_b64(n.e)}


class ES256:
    name = "ES256"
    def __init__(self):
        self.sk = ec.generate_private_key(ec.SECP256R1()); self.pk = self.sk.public_key()
    def sign(self, m):
        r, s = decode_dss_signature(self.sk.sign(m, ec.ECDSA(hashes.SHA256())))
        return r.to_bytes(32, "big") + s.to_bytes(32, "big")
    def verify(self, sig, m):
        self.pk.verify(encode_dss_signature(int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big")),
                       m, ec.ECDSA(hashes.SHA256()))
    def jwk(self):
        n = self.pk.public_numbers()
        return {"kty": "EC", "crv": "P-256", "x": b64u(n.x.to_bytes(32, "big")), "y": b64u(n.y.to_bytes(32, "big"))}


class Ed25519:
    name = "Ed25519"
    def __init__(self):
        self.sk = ed25519.Ed25519PrivateKey.generate(); self.pk = self.sk.public_key()
    def sign(self, m): return self.sk.sign(m)
    def verify(self, s, m): self.pk.verify(s, m)
    def jwk(self): return {"kty": "OKP", "crv": "Ed25519", "x": b64u(_raw(self.pk))}


def _mldsa(level):
    cls = {44: mldsa.MLDSA44PrivateKey, 65: mldsa.MLDSA65PrivateKey, 87: mldsa.MLDSA87PrivateKey}[level]
    class M:
        name = f"ML-DSA-{level}"
        def __init__(self):
            self.sk = cls.generate(); self.pk = self.sk.public_key()
        def sign(self, m, ctx=None): return self.sk.sign(m, ctx) if ctx else self.sk.sign(m)
        def verify(self, s, m, ctx=None): self.pk.verify(s, m, ctx) if ctx else self.pk.verify(s, m)
        def jwk(self):  # RFC 9964 "AKP" key type
            return {"kty": "AKP", "alg": self.name, "pub": b64u(_raw(self.pk))}
    return M


MLDSA44, MLDSA65, MLDSA87 = _mldsa(44), _mldsa(65), _mldsa(87)


class Composite:
    """Composite ML-DSA following the LAMPS/JOSE composite construction:
    M' = Prefix || Label || len(ctx) || ctx || PH(M);  sig = mldsaSig || tradSig."""
    PREFIX = b"CompositeAlgorithmSignatures2025"
    def __init__(self, pq_cls, trad_cls, label, ph=hashlib.sha256):
        self.pq, self.trad, self.label, self.ph = pq_cls(), trad_cls(), label.encode(), ph
        self.name = f"{self.pq.name}-{'ES256' if trad_cls is ES256 else trad_cls.name}"
        self.pqlen = {"ML-DSA-44": 2420, "ML-DSA-65": 3309, "ML-DSA-87": 4627}[self.pq.name]
    def _mprime(self, m):
        return self.PREFIX + self.label + b"\x00" + self.ph(m).digest()
    def sign(self, m):
        mp = self._mprime(m)
        return self.pq.sign(mp, self.label) + self.trad.sign(mp)
    def verify(self, s, m):
        mp = self._mprime(m)
        self.pq.verify(s[:self.pqlen], mp, self.label)
        self.trad.verify(s[self.pqlen:], mp)
    def jwk(self):
        pq_pub = _raw(self.pq.pk)
        tj = self.trad.jwk()
        if "y" in tj:  # uncompressed EC point
            trad_pub = b"\x04" + b64d(tj["x"]) + b64d(tj["y"])
        else:
            trad_pub = b64d(tj["x"])
        return {"kty": "AKP", "alg": self.name, "pub": b64u(pq_pub + trad_pub)}


def all_algs():
    return [
        RS256(), ES256(), Ed25519(), MLDSA44(), MLDSA65(), MLDSA87(),
        Composite(MLDSA44, ES256, "COMPSIG-MLDSA44-ECDSA-P256-SHA256"),
        Composite(MLDSA65, ES256, "COMPSIG-MLDSA65-ECDSA-P256-SHA512", hashlib.sha512),
        Composite(MLDSA44, Ed25519, "COMPSIG-MLDSA44-Ed25519-SHA512", hashlib.sha512),
    ]


def jws_alg(a):
    return {"Ed25519": "EdDSA"}.get(a.name, a.name)


# ---------- JWS compact ----------
def sign_jws(a, payload: dict, kid="k1") -> str:
    h = b64u(json.dumps({"alg": jws_alg(a), "kid": kid, "typ": "JWT"}, separators=(",", ":")).encode())
    p = b64u(json.dumps(payload, separators=(",", ":")).encode())
    si = f"{h}.{p}".encode()
    return f"{h}.{p}.{b64u(a.sign(si))}"


def verify_jws(a, tok: str) -> dict:
    h, p, s = tok.split(".")
    hdr = json.loads(b64d(h))
    assert hdr["alg"] == jws_alg(a)
    a.verify(b64d(s), f"{h}.{p}".encode())
    return json.loads(b64d(p))
