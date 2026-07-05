import dns.resolver

RECORD_TYPES = ["A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"]


def dns_lookup(domain, timeout=5):
    resolver = dns.resolver.Resolver()
    resolver.lifetime = timeout
    resolver.timeout = timeout

    result = {"target": domain, "records": {}}

    for rtype in RECORD_TYPES:
        try:
            answers = resolver.resolve(domain, rtype)
            result["records"][rtype] = [r.to_text() for r in answers]
        except dns.resolver.NoAnswer:
            result["records"][rtype] = []
        except dns.resolver.NXDOMAIN:
            result["error"] = f"domain does not exist: {domain}"
            return result
        except Exception as exc:
            result["records"][rtype] = [f"error: {exc}"]

    return result
