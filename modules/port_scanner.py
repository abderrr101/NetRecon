# Only scan hosts you own or have explicit permission to test.
# Unauthorized port scanning may be illegal depending on your jurisdiction.

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

COMMON_PORTS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB",
    993: "IMAPS", 995: "POP3S", 3306: "MySQL", 3389: "RDP",
    5432: "PostgreSQL", 6379: "Redis", 8080: "HTTP-Alt", 8443: "HTTPS-Alt",
}


def _scan_port(host, port, timeout):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            open_ = sock.connect_ex((host, port)) == 0
            return port, open_, COMMON_PORTS.get(port, "unknown")
    except Exception:
        return port, False, "error"


def port_scanner(target, ports=None, timeout=0.7, max_workers=100):
    try:
        ip = socket.gethostbyname(target)
    except socket.gaierror as exc:
        return {"error": str(exc), "target": target}

    if ports is None:
        ports = sorted(COMMON_PORTS.keys())

    open_ports = []
    closed = 0

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(_scan_port, ip, p, timeout): p for p in ports}
        for future in as_completed(futures):
            port, is_open, service = future.result()
            if is_open:
                open_ports.append({"port": port, "service": service})
            else:
                closed += 1

    open_ports.sort(key=lambda x: x["port"])

    return {
        "target": target,
        "resolved_ip": ip,
        "ports_scanned": len(ports),
        "open_ports": open_ports,
        "closed_or_filtered": closed,
    }
