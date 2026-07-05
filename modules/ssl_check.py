import ssl
import socket
from datetime import datetime


def _flatten(pairs):
    out = {}
    for item in pairs:
        for k, v in item:
            out[k] = v
    return out


def ssl_check(hostname, port=443, timeout=8):
    hostname = hostname.replace("https://", "").replace("http://", "").split("/")[0]

    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((hostname, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
    except Exception as exc:
        return {"error": str(exc), "target": hostname}

    subject = _flatten(cert.get("subject", []))
    issuer = _flatten(cert.get("issuer", []))

    not_after = cert.get("notAfter")
    days_left = None
    if not_after:
        try:
            expires = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
            days_left = (expires - datetime.utcnow()).days
        except ValueError:
            pass

    return {
        "target": hostname,
        "subject_common_name": subject.get("commonName", "n/a"),
        "issuer": issuer.get("commonName", "n/a"),
        "issuer_organization": issuer.get("organizationName", "n/a"),
        "valid_from": cert.get("notBefore"),
        "valid_until": not_after,
        "days_remaining": days_left,
        "subject_alt_names": [x[1] for x in cert.get("subjectAltName", [])],
        "serial_number": cert.get("serialNumber"),
        "version": cert.get("version"),
    }
