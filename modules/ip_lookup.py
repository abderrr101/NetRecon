import socket
import requests

API_URL = "http://ip-api.com/json/{}"
FIELDS = (
    "status,message,country,countryCode,region,regionName,"
    "city,zip,lat,lon,timezone,isp,org,as,query"
)


def resolve_hostname(target):
    try:
        socket.inet_aton(target)
        return target
    except OSError:
        pass
    try:
        return socket.gethostbyname(target)
    except socket.gaierror as exc:
        raise ValueError(f"could not resolve host: {target}") from exc


def ip_lookup(target, timeout=8):
    ip = resolve_hostname(target)

    try:
        resp = requests.get(API_URL.format(ip), params={"fields": FIELDS}, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as exc:
        return {"error": str(exc), "target": target}

    if data.get("status") != "success":
        return {"error": data.get("message", "lookup failed"), "target": target}

    return {
        "target": target,
        "ip": data.get("query"),
        "country": data.get("country"),
        "country_code": data.get("countryCode"),
        "region": data.get("regionName"),
        "city": data.get("city"),
        "zip": data.get("zip"),
        "latitude": data.get("lat"),
        "longitude": data.get("lon"),
        "timezone": data.get("timezone"),
        "isp": data.get("isp"),
        "organization": data.get("org"),
        "as_number": data.get("as"),
    }
