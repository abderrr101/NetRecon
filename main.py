#!/usr/bin/env python3
"""
NetRecon - a small network recon toolkit.

Modules included: IP/GeoIP lookup, WHOIS, DNS lookup, HTTP headers,
SSL certificate check, and a basic port scanner.

Only run the port scanner against hosts you own or are authorized to test.
"""

import argparse
import sys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import box

from modules.ip_lookup import ip_lookup
from modules.whois_lookup import whois_lookup
from modules.dns_lookup import dns_lookup
from modules.http_headers import http_headers
from modules.ssl_check import ssl_check
from modules.port_scanner import port_scanner
from utils.output import save_all

console = Console()


def print_banner():
    console.print(Panel.fit(
        "[bold cyan]NetRecon[/bold cyan]\n[dim]network recon toolkit[/dim]",
        border_style="cyan",
        box=box.ROUNDED,
    ))


def print_table(title, data):
    table = Table(title=title, box=box.ROUNDED, show_lines=True)
    table.add_column("field", style="cyan", no_wrap=True)
    table.add_column("value", style="white")
    for key, value in data.items():
        if isinstance(value, (list, dict)):
            value = str(value)
        table.add_row(str(key), str(value) if value is not None else "-")
    console.print(table)


def run_with_spinner(label, func, *args, **kwargs):
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        progress.add_task(description=label, total=None)
        return func(*args, **kwargs)


def handle_result(result, title, prefix, save=True):
    if result.get("error"):
        console.print(f"[bold red]error:[/bold red] {result['error']}")
        return
    print_table(title, result)
    if save:
        paths = save_all(result, prefix)
        console.print(f"[dim]saved to {paths['json']} and {paths['txt']}[/dim]")


def parse_port_range(range_str):
    if "-" in range_str:
        start, end = range_str.split("-")
        return list(range(int(start), int(end) + 1))
    return [int(p.strip()) for p in range_str.split(",")]


def cmd_ip(target):
    result = run_with_spinner(f"looking up {target}", ip_lookup, target)
    handle_result(result, f"ip / geoip: {target}", "ip_lookup")


def cmd_whois(target):
    result = run_with_spinner(f"querying whois for {target}", whois_lookup, target)
    handle_result(result, f"whois: {target}", "whois")


def cmd_dns(target):
    result = run_with_spinner(f"resolving dns for {target}", dns_lookup, target)
    if result.get("error"):
        console.print(f"[bold red]error:[/bold red] {result['error']}")
        return
    flat = {"target": result["target"], **result["records"]}
    handle_result(flat, f"dns: {target}", "dns")


def cmd_headers(target):
    result = run_with_spinner(f"fetching headers for {target}", http_headers, target)
    handle_result(result, f"http headers: {target}", "http_headers")


def cmd_ssl(target):
    result = run_with_spinner(f"checking certificate for {target}", ssl_check, target)
    handle_result(result, f"ssl certificate: {target}", "ssl_check")


def cmd_ports(target, port_range=None):
    console.print(Panel(
        "Only scan hosts you own or are authorized to test.",
        border_style="yellow",
    ))
    ports = parse_port_range(port_range) if port_range else None
    result = run_with_spinner(f"scanning ports on {target}", port_scanner, target, ports)

    if result.get("error"):
        console.print(f"[bold red]error:[/bold red] {result['error']}")
        return

    table = Table(title=f"port scan: {target}", box=box.ROUNDED)
    table.add_column("port", style="cyan")
    table.add_column("service", style="magenta")
    table.add_column("state", style="green")

    if result["open_ports"]:
        for item in result["open_ports"]:
            table.add_row(str(item["port"]), item["service"], "open")
    else:
        table.add_row("-", "-", "no open ports found")

    console.print(table)
    console.print(f"[dim]scanned {result['ports_scanned']} ports, "
                  f"{result['closed_or_filtered']} closed/filtered[/dim]")

    paths = save_all(result, "port_scan")
    console.print(f"[dim]saved to {paths['json']} and {paths['txt']}[/dim]")


def cmd_all(target):
    console.rule(f"[bold cyan]running all checks on {target}[/bold cyan]")
    cmd_ip(target)
    cmd_whois(target)
    cmd_dns(target)
    cmd_headers(target)
    cmd_ssl(target)
    cmd_ports(target, "1-1024")


def interactive_menu():
    print_banner()
    options = {
        "1": ("ip / geoip lookup", cmd_ip),
        "2": ("whois lookup", cmd_whois),
        "3": ("dns lookup", cmd_dns),
        "4": ("http headers", cmd_headers),
        "5": ("ssl certificate check", cmd_ssl),
        "6": ("port scanner", None),
        "7": ("run all checks", cmd_all),
    }

    while True:
        console.print()
        for key, (label, _) in options.items():
            console.print(f"  [cyan]{key}[/cyan] - {label}")
        console.print("  [red]0[/red] - quit")

        choice = Prompt.ask("choice", choices=["0"] + list(options.keys()), default="0")

        if choice == "0":
            break

        target = Prompt.ask("target (domain or ip)")

        if choice == "6":
            port_range = Prompt.ask(
                "port range (e.g. 1-1024), leave blank for common ports",
                default="",
            )
            cmd_ports(target, port_range or None)
        else:
            options[choice][1](target)


def build_parser():
    parser = argparse.ArgumentParser(description="NetRecon - network recon toolkit")
    parser.add_argument("--ip", metavar="TARGET", help="ip / geoip lookup")
    parser.add_argument("--whois", metavar="DOMAIN", help="whois lookup")
    parser.add_argument("--dns", metavar="DOMAIN", help="dns lookup")
    parser.add_argument("--headers", metavar="URL", help="fetch http headers")
    parser.add_argument("--ssl", metavar="DOMAIN", help="check ssl certificate")
    parser.add_argument("--ports", metavar="TARGET", help="port scan (authorized targets only)")
    parser.add_argument("--port-range", metavar="RANGE", help="e.g. 1-1024 or 80,443,8080")
    parser.add_argument("--all", metavar="TARGET", help="run every check against one target")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not any(vars(args).values()):
        interactive_menu()
        return

    print_banner()

    if args.ip:
        cmd_ip(args.ip)
    if args.whois:
        cmd_whois(args.whois)
    if args.dns:
        cmd_dns(args.dns)
    if args.headers:
        cmd_headers(args.headers)
    if args.ssl:
        cmd_ssl(args.ssl)
    if args.ports:
        cmd_ports(args.ports, args.port_range)
    if args.all:
        cmd_all(args.all)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\ninterrupted")
        sys.exit(0)
