"""Write m365-eop.txt: IPv4 ranges Microsoft 365 uses to deliver mail on TCP 25.

Source: the official Microsoft 365 endpoint service. The previous file is kept
when the answer looks wrong, because routers allow port 25 from this list.
"""
import ipaddress
import json
import urllib.request

URL = ("https://endpoints.office.com/endpoints/worldwide"
       "?ServiceAreas=Exchange&clientrequestid=7f0c2a52-6f0e-4f0b-9a55-3d1f6f2b8c11")
HOST = "*.mail.protection.outlook.com"


def select(endpoints):
    nets = set()
    for item in endpoints:
        if "25" in item.get("tcpPorts", "").split(",") and HOST in item.get("urls", []):
            for text in item.get("ips", []):
                net = ipaddress.ip_network(text)
                if net.version == 4:
                    if net.prefixlen < 12 or not net.is_global:
                        raise ValueError(f"suspicious range {net}")
                    nets.add(net)
    if not 2 <= len(nets) <= 40:
        raise ValueError(f"unexpected range count {len(nets)}")
    return sorted(nets)


if __name__ == "__main__":
    with urllib.request.urlopen(URL, timeout=60) as response:
        ranges = select(json.load(response))
    with open("m365-eop.txt", "w", newline="\n") as out:
        out.writelines(f"{net}\n" for net in ranges)
    print(f"m365-eop.txt: {len(ranges)} ranges")