import whois


def _fmt(value):
    if isinstance(value, list):
        return [str(v) for v in value]
    return str(value) if value is not None else None


def whois_lookup(domain):
    try:
        data = whois.whois(domain)
    except Exception as exc:
        return {"error": str(exc), "target": domain}

    if not data or not data.domain_name:
        return {"error": "no whois data found for this domain", "target": domain}

    return {
        "target": domain,
        "domain_name": _fmt(data.domain_name),
        "registrar": _fmt(data.registrar),
        "creation_date": _fmt(data.creation_date),
        "expiration_date": _fmt(data.expiration_date),
        "updated_date": _fmt(data.updated_date),
        "name_servers": _fmt(data.name_servers),
        "status": _fmt(data.status),
        "emails": _fmt(data.emails),
        "org": _fmt(getattr(data, "org", None)),
        "country": _fmt(getattr(data, "country", None)),
    }
