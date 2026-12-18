"""Build aggregated IPv4 prefix lists per ISP from RIPEstat announced-prefixes."""
import ipaddress
import json
import pathlib
import time
import urllib.request

ISPS = {"isp-vnpt": "AS45899", "isp-viettel": "AS7552", "isp-fpt": "AS18403"}
URL = "https://stat.ripe.net/data/announced-prefixes/data.json?sourceapp=mikrotik-isp-lists&resource="
MIN_RAW = 500             # a partial RIPEstat answer must never replace a good list
MIN_KEEP = 0.7            # new list must still cover 70% of the previous address count
MAX_LINES = 1000          # keeps router work and the RAM disk small


def fetch(asn):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(URL + asn, timeout=90) as r:
                return [p["prefix"] for p in json.load(r)["data"]["prefixes"]]
        except (OSError, ValueError, KeyError):
            if attempt == 3:
                raise
            time.sleep(20 * (attempt + 1))


def collapse(prefixes):
    nets = {ipaddress.ip_network(p) for p in prefixes if ":" not in p}
    bad = [str(n) for n in nets if not n.is_global or n.prefixlen < 8]
    if bad:
        raise SystemExit(f"unexpected prefixes: {bad[:5]}")
    return nets, list(ipaddress.collapse_addresses(nets))


def size(nets):
    return sum(n.num_addresses for n in nets)


def main():
    out = {}
    for name, asn in ISPS.items():
        raw, nets = collapse(fetch(asn))
        path = pathlib.Path(name + ".txt")
        old = [ipaddress.ip_network(x) for x in path.read_text().split()] if path.exists() else []
        print(f"{name} {asn}: raw={len(raw)} collapsed={len(nets)} previous={len(old)}")
        if len(raw) < MIN_RAW or len(nets) > MAX_LINES:
            raise SystemExit(f"{name}: count out of range, nothing written")
        if old and size(nets) < MIN_KEEP * size(old):
            raise SystemExit(f"{name}: shrank too much, nothing written")
        out[path] = "".join(f"{n}\n" for n in nets)
    for path, text in out.items():   # write only when every list passed
        path.write_text(text, newline="\n")


if __name__ == "__main__":
    main()
