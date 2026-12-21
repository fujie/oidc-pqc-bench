"""Tiny HTTP/1.1-over-TLS server and client on pyOpenSSL (bundled OpenSSL 4.0.x),
so that PQ/hybrid TLS groups and ML-DSA certificates can be used end to end."""
import socket, threading, json
from urllib.parse import urlsplit, parse_qsl
from OpenSSL import SSL
from OpenSSL._util import lib as _lib


def _groups(ctx, groups):
    assert _lib.SSL_CTX_set1_curves_list(ctx._context, groups.encode()) == 1, groups


def server_ctx(chain, key, groups):
    c = SSL.Context(SSL.TLS_METHOD); c.set_min_proto_version(SSL.TLS1_3_VERSION)
    c.use_certificate_chain_file(chain); c.use_privatekey_file(key); _groups(c, groups)
    c.set_options(SSL.OP_NO_TICKET); c.set_session_cache_mode(SSL.SESS_CACHE_OFF)
    return c


def client_ctx(cafile, groups):
    c = SSL.Context(SSL.TLS_METHOD); c.set_min_proto_version(SSL.TLS1_3_VERSION)
    c.load_verify_locations(cafile); c.set_verify(SSL.VERIFY_PEER, lambda *a: a[-1])
    _groups(c, groups); c.set_options(SSL.OP_NO_TICKET); c.set_session_cache_mode(SSL.SESS_CACHE_OFF)
    return c


def _read_msg(conn, buf):
    """Read one HTTP message; returns (head_lines, body, rest_buf) or None on EOF."""
    while b"\r\n\r\n" not in buf:
        try: d = conn.recv(65536)
        except (SSL.ZeroReturnError, SSL.SysCallError): return None
        if not d: return None
        buf += d
    head, buf = buf.split(b"\r\n\r\n", 1)
    lines = head.decode().split("\r\n")
    hdrs = {k.lower(): v.strip() for k, v in (l.split(":", 1) for l in lines[1:])}
    n = int(hdrs.get("content-length", 0))
    while len(buf) < n:
        buf += conn.recv(65536)
    return lines[0], hdrs, buf[:n], buf[n:]


class Server:
    """handler(method, path, query:dict, headers:dict, body:bytes) -> (status, headers:dict, body:bytes)"""
    def __init__(self, port, ctx, handler):
        self.ctx, self.handler = ctx, handler
        self.ls = socket.socket(); self.ls.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.ls.bind(("127.0.0.1", port)); self.ls.listen(128)

    def serve_forever(self):
        while True:
            s, _ = self.ls.accept()
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            threading.Thread(target=self._conn, args=(s,), daemon=True).start()

    def _conn(self, s):
        conn = SSL.Connection(self.ctx, s); conn.set_accept_state()
        buf = b""
        try:
            conn.do_handshake()
            while True:
                m = _read_msg(conn, buf)
                if m is None: break
                reqline, hdrs, body, buf = m
                meth, target, _ = reqline.split(" ")
                u = urlsplit(target)
                st, rh, rb = self.handler(meth, u.path, dict(parse_qsl(u.query)), hdrs, body)
                close = hdrs.get("connection", "").lower() == "close"
                rh = dict(rh, **{"Content-Length": str(len(rb)), "Connection": "close" if close else "keep-alive"})
                conn.sendall(f"HTTP/1.1 {st}\r\n".encode() +
                             "".join(f"{k}: {v}\r\n" for k, v in rh.items()).encode() + b"\r\n" + rb)
                if close: break
        except (SSL.Error, OSError):
            pass
        finally:
            try: conn.shutdown()
            except Exception: pass
            s.close()


class Client:
    """HTTPS client; keepalive=False opens a fresh TLS connection per request."""
    def __init__(self, ctx, host, port, keepalive=False):
        self.ctx, self.host, self.port, self.keepalive = ctx, host, port, keepalive
        self.conn = None; self.buf = b""; self.handshakes = 0; self.bytes_in = 0

    def _connect(self):
        s = socket.create_connection((self.host, self.port)); s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        c = SSL.Connection(self.ctx, s); c.set_tlsext_host_name(b"localhost"); c.set_connect_state()
        c.do_handshake(); self.handshakes += 1; self.conn, self.buf = c, b""

    def request(self, meth, path, headers=None, body=b""):
        if self.conn is None: self._connect()
        h = {"Host": "localhost", "Content-Length": str(len(body)),
             "Connection": "keep-alive" if self.keepalive else "close", **(headers or {})}
        self.conn.sendall(f"{meth} {path} HTTP/1.1\r\n".encode() +
                          "".join(f"{k}: {v}\r\n" for k, v in h.items()).encode() + b"\r\n" + body)
        status, hdrs, rb, self.buf = _read_msg(self.conn, self.buf)
        self.bytes_in += len(rb)
        if not self.keepalive:
            try: self.conn.shutdown()
            except Exception: pass
            try: self.conn.sock_shutdown(socket.SHUT_RDWR)
            except OSError: pass
            self.conn.close(); self.conn = None
        return int(status.split(" ")[1]), hdrs, rb
