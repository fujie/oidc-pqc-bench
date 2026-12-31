"""Record the machine and software environment of a benchmark run (env.json)."""
import json, os, platform, subprocess, sys, socket, datetime, tempfile


def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def cpu_info():
    info = {"model": "", "flags": []}
    if os.path.exists("/proc/cpuinfo"):
        txt = open("/proc/cpuinfo").read()
        for line in txt.splitlines():
            k, _, v = line.partition(":")
            k = k.strip().lower()
            if k in ("model name", "hardware", "cpu model") and not info["model"]:
                info["model"] = v.strip()
            if k in ("flags", "features") and not info["flags"]:
                want = {"avx2", "avx512f", "aes", "sha_ni", "bmi2", "asimd", "sha3", "sha512", "pmull", "sve", "sve2"}
                info["flags"] = sorted(set(v.split()) & want)
        if not info["model"]:
            info["model"] = sh("lscpu | grep -i 'model name' | cut -d: -f2").strip()
    elif sys.platform == "darwin":
        info["model"] = sh("sysctl -n machdep.cpu.brand_string")
    return info


def cpu_detail():
    """Identification, clock and caches. Inside a guest the reported MHz can be nominal,
    so clock_probe measures the effective clock (x86-64 only) before the benchmark starts."""
    d = {}
    if os.path.exists("/proc/cpuinfo"):
        want = {"cpu family": "family", "model": "model", "stepping": "stepping",
                "microcode": "microcode", "cpu mhz": "reported_mhz"}
        for line in open("/proc/cpuinfo"):
            k, _, v = line.partition(":")
            k = want.get(k.strip().lower())
            if k and k not in d:
                d[k] = v.strip()
        lscpu = sh("LC_ALL=C lscpu")
        for line in lscpu.splitlines():
            k, _, v = line.partition(":")
            k = k.strip().lower()
            if k in ("cpu max mhz", "thread(s) per core", "core(s) per socket", "socket(s)",
                     "l1d cache", "l1i cache", "l2 cache", "l3 cache"):
                d[k.replace(" ", "_").replace("(s)", "s")] = v.strip()
    elif sys.platform == "darwin":
        for line in sh("sysctl hw.perflevel0 hw.perflevel1 hw.l1dcachesize hw.l1icachesize hw.l2cachesize").splitlines():
            k, _, v = line.partition(":")
            d[k.strip()] = v.strip()
    d["clock_probe"] = clock_probe()
    return d


def clock_probe():
    if platform.machine().lower() not in ("x86_64", "amd64"):
        return None
    with tempfile.TemporaryDirectory() as tmp:
        exe = os.path.join(tmp, "cpu_clock")
        out = sh(f"cc -O2 -o '{exe}' '{os.path.join(HERE, 'tools', 'cpu_clock.c')}' && '{exe}'")
    try:
        return json.loads(out)
    except ValueError:
        return None


def mem_gb():
    if os.path.exists("/proc/meminfo"):
        for line in open("/proc/meminfo"):
            if line.startswith("MemTotal"):
                return round(int(line.split()[1]) / 1024 / 1024, 1)
    if sys.platform == "darwin":
        v = sh("sysctl -n hw.memsize")
        return round(int(v) / 1024 ** 3, 1) if v else None
    return None


HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_env_file(name):
    d = {}
    p = os.path.join(HERE, name)
    if os.path.exists(p):
        for line in open(p):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1); d[k] = v.strip('"')
    return d


def stamp():
    return read_env_file(".tools/STAMP")


def pinned_ok(crypt, pyossl, tls_ossl):
    v = read_env_file("versions.env")
    if not v:
        return None
    return (platform.python_version() == v.get("PYTHON_VERSION")
            and crypt.get("version") == v.get("CRYPTOGRAPHY_VERSION")
            and crypt.get("openssl", "").startswith(f"OpenSSL {v.get('OPENSSL_VERSION')} ")
            and pyossl == v.get("PYOPENSSL_VERSION")
            and f"OpenSSL {v.get('OPENSSL_VERSION')} " in tls_ossl + " ")


def main():
    ossl = os.environ.get("OSSL", "")
    env = dict(os.environ, LD_LIBRARY_PATH=f"{ossl}/lib:{ossl}/lib64") if ossl else os.environ
    tls_ossl = subprocess.run([f"{ossl}/bin/openssl" if ossl else "openssl", "version"],
                              capture_output=True, text=True, env=env).stdout.strip()
    try:
        import cryptography
        from cryptography.hazmat.backends.openssl.backend import backend
        crypt = {"version": cryptography.__version__, "openssl": backend.openssl_version_text()}
        try:
            from OpenSSL import SSL
            crypt["openssl_cflags"] = SSL.OpenSSL_version(SSL.OPENSSL_CFLAGS).decode()
        except Exception:
            pass
    except Exception as e:
        crypt = {"error": str(e)}
    try:
        import OpenSSL
        pyossl = OpenSSL.__version__
    except Exception:
        pyossl = None
    cpu = cpu_info()
    out = {
        "label": os.environ.get("LABEL") or socket.gethostname(),
        "instance_type": os.environ.get("INSTANCE_TYPE", ""),
        "notes": os.environ.get("NOTES", ""),
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "mode": os.environ.get("MODE", "full"),
        "os": platform.platform(),
        "arch": platform.machine(),
        "cpu_model": cpu["model"],
        "cpu_flags": cpu["flags"],
        "cpu_detail": cpu_detail(),
        "logical_cpus": os.cpu_count(),
        "mem_gb": mem_gb(),
        "virtualization": sh("systemd-detect-virt 2>/dev/null") or "",
        "in_container": os.path.exists("/.dockerenv") or os.environ.get("IN_DOCKER") == "1",
        "python": platform.python_version(),
        "cryptography": crypt,
        "pyopenssl": pyossl,
        "tls_openssl": tls_ossl,
        "toolchain": stamp(),
        "pinned_ok": pinned_ok(crypt, pyossl, tls_ossl),
    }
    path = os.path.join(os.environ.get("OUT", "."), "env.json")
    json.dump(out, open(path, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
