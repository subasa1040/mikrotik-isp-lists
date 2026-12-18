# mikrotik-isp-lists

Aggregated IPv4 prefixes announced by Vietnamese ISPs, one CIDR per line, refreshed daily.

| File | AS |
|---|---|
| `isp-vnpt.txt` | AS45899 |
| `isp-viettel.txt` | AS7552 |
| `isp-fpt.txt` | AS18403 |

Source: [RIPEstat announced-prefixes](https://stat.ripe.net/docs/data_api). `build_lists.py` merges overlapping and adjacent prefixes and refuses to publish a list that looks incomplete. Data only: nothing here is meant to be imported as a script.
