# NetRecon

A small command-line toolkit for basic network reconnaissance :D Wraps a few
common lookups (IP/GeoIP, WHOIS, DNS, HTTP headers, SSL cert info, and a simple port scanner) behind one CLI with a Rich-based UI 

Only use the port scanner against hosts u own or have explicit permission D:
to test. Scanning systems without authorization is illegal in most places :)

## Features

- IP lookup / GeoIP (country, city, ISP, coordinates, timezone)
- WHOIS lookup (registrar, dates, name servers, status)
- DNS lookup (A, AAAA, MX, NS, TXT, CNAME, SOA)
- HTTP header inspection (server, redirects, content type)
- SSL certificate check (issuer, expiry, SANs)
- Basic TCP port scanner (common ports or custom range)
- Results saved as both JSON and TXT under `results/`

## Requirements

- Python 3.9+ 

## Install

```bash
git clone https://github.com/abderrr101/netrecon.git
cd netrecon
python3 -m venv venv
source venv/bin/activate    # venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## Usage

Interactive menu:

```bash
python3 main.py
```

Or run checks directly:

```bash
python3 main.py --ip 8.8.8.8
python3 main.py --whois example.com
python3 main.py --dns example.com
python3 main.py --headers example.com
python3 main.py --ssl example.com
python3 main.py --ports example.com
python3 main.py --ports example.com --port-range 1-1024
python3 main.py --all example.com
```
(Just run the main file, no need to complicate things:)
`--help` lists all options.

## Project layout

```
netrecon/
├── main.py
├── modules/
│   ├── ip_lookup.py
│   ├── whois_lookup.py
│   ├── dns_lookup.py
│   ├── http_headers.py
│   ├── ssl_check.py
│   └── port_scanner.py
├── utils/
│   └── output.py
├── results/
├── requirements.txt
├── LICENSE
└── .gitignore
```

## Output

Every check is printed as a table and saved under `results/`, e.g.:

```
results/ip_lookup_20260705_143210.json
results/ip_lookup_20260705_143210.txt
```

## Dependencies

- [rich](https://github.com/Textualize/rich)
- [requests](https://github.com/psf/requests)
- [python-whois](https://github.com/richardpenman/whois)
- [dnspython](https://github.com/rthalley/dnspython)

## License

MIT, see [LICENSE](LICENSE).

## Disclaimer

This tool is for educational and authorized testing use only u're
responsible for how u use it( I'm serious abt this Hackers usually use these tools to discover their targets, so consider them educational tools and nothing more )
# NetRecon
