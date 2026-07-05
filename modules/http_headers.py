import requests


def http_headers(url, timeout=8):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        resp = requests.get(url, timeout=timeout, allow_redirects=True)
    except requests.RequestException as exc:
        return {"error": str(exc), "target": url}

    return {
        "target": url,
        "final_url": resp.url,
        "status_code": resp.status_code,
        "headers": dict(resp.headers),
        "server": resp.headers.get("Server", "n/a"),
        "powered_by": resp.headers.get("X-Powered-By", "n/a"),
        "content_type": resp.headers.get("Content-Type", "n/a"),
        "redirect_history": [r.url for r in resp.history],
    }
