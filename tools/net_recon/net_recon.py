
#!/usr/bin/env python3

import subprocess
import xml.etree.ElementTree as ET
import re
import ipaddress

from rich.console import Console
from rich.panel import Panel

console = Console(width=38)


def run(cmd, timeout=120):
    try:
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout
        )
    except subprocess.TimeoutExpired:
        return None


def detect_network():

    result = run(["ip", "-4", "route", "show"])

    if result:
        for line in result.stdout.splitlines():
            match = re.search(
                r'(\d+\.\d+\.\d+\.\d+/\d+)\s+dev\s+',
                line
            )
            if match:
                return match.group(1)

    return input("Digite sua rede: ")


def detect_gateway():

    result = run(["ip", "-4", "route", "show", "default"])

    if result:
        for line in result.stdout.splitlines():
            match = re.search(r'default via (\d+\.\d+\.\d+\.\d+)', line)

            if match:
                return match.group(1)

    return None


def discover(network):

    console.print("\n[yellow][*] Mapeando dispositivos...[/yellow]")

    result = run([
        "nmap", "-sn", "-n", "-oX", "-", network
    ])

    if not result or not result.stdout:
        return []

    root = ET.fromstring(result.stdout)
    hosts = []

    for host in root.findall("host"):

        status = host.find("status")

        if status is None or status.get("state") != "up":
            continue

        data = {
            "ip": "",
            "mac": "Não disponível",
            "vendor": "Desconhecido",
            "hostname": "Sem hostname",
            "ports": []
        }

        for addr in host.findall("address"):

            if addr.get("addrtype") == "ipv4":
                data["ip"] = addr.get("addr")

            elif addr.get("addrtype") == "mac":
                data["mac"] = addr.get("addr")
                data["vendor"] = addr.get(
                    "vendor", "Desconhecido"
                )

        names = host.find("hostnames")

        if names is not None:
            hostname = names.find("hostname")

            if hostname is not None:
                data["hostname"] = hostname.get("name")

        if data["ip"]:
            hosts.append(data)

    return hosts


def scan_ports(host):

    result = run([
        "nmap", "-n", "-sV", "--version-light",
        "--top-ports", "100", "-oX", "-", host["ip"]
    ], timeout=180)

    if not result or not result.stdout:
        return

    root = ET.fromstring(result.stdout)

    for port in root.findall(".//port"):

        state = port.find("state")

        if state is None or state.get("state") != "open":
            continue

        service = port.find("service")

        info = {
            "port": port.get("portid"),
            "protocol": port.get("protocol"),
            "service": "Desconhecido",
            "version": ""
        }

        if service is not None:

            info["service"] = service.get(
                "name", "Desconhecido"
            )

            info["version"] = " ".join(filter(None, [
                service.get("product"),
                service.get("version"),
                service.get("extrainfo")
            ]))

        host["ports"].append(info)


def ssh_fingerprint(host):

    for port in host["ports"]:

        if port["service"] != "ssh":
            continue

        result = run([
            "ssh-keyscan", "-T", "3",
            "-p", port["port"], host["ip"]
        ], timeout=10)

        if not result or not result.stdout.strip():
            continue

        fingerprint = subprocess.run(
            ["ssh-keygen", "-lf", "-"],
            input=result.stdout,
            capture_output=True,
            text=True
        )

        if fingerprint.stdout:
            host["ssh"] = fingerprint.stdout.strip()

        return


def show_inventory(hosts):

    console.print("\n[bold cyan]NETWORK INVENTORY[/bold cyan]")

    for host in hosts:

        ports = host["ports"]

        port_text = "\n".join(
            f"{p['port']}/{p['protocol']} {p['service']}"
            + (f" - {p['version']}" if p['version'] else "")
            for p in ports
        ) or "Nenhuma identificada"

        content = (
            f"[cyan]IP:[/cyan] {host['ip']}\n"
            f"[cyan]HOST:[/cyan] {host['hostname']}\n"
            f"[cyan]MAC:[/cyan] {host['mac']}\n"
            f"[cyan]FABRICANTE:[/cyan] {host['vendor']}\n"
            f"\n[green]PORTAS ABERTAS:[/green]\n"
            f"{port_text}"
        )

        console.print(Panel(
            content,
            title="DEVICE",
            border_style="green",
            expand=False
        ))

        if "ssh" in host:
            console.print(Panel(
                host["ssh"],
                title=f"SSH - {host['ip']}",
                border_style="yellow",
                expand=False
            ))


def scan_network(network=None, display=True):

    if display:
        console.print(Panel(
            "[bold cyan]NETWORK RECON[/bold cyan]\n"
            "Local Network Discovery & Service Scanner",
            border_style="cyan",
            expand=False
        ))

    if network is None:
        network = detect_network()

    try:
        ipaddress.ip_network(network, strict=False)
    except ValueError:
        if display:
            console.print("[red]Rede inválida![/red]")
        return None

    gateway = detect_gateway()

    if display:
        console.print(f"[cyan]Rede alvo:[/cyan] {network}")

    hosts = discover(network)

    if not hosts:
        if display:
            console.print("[red]Nenhum dispositivo encontrado.[/red]")
        return None

    if display:
        console.print(
            f"\n[green]Encontrados {len(hosts)} dispositivos.[/green]"
        )

    for host in hosts:

        if display:
            console.print(
                f"[yellow]Investigando {host['ip']}...[/yellow]"
            )

        scan_ports(host)
        ssh_fingerprint(host)

    if display:
        show_inventory(hosts)

    total_ports = sum(len(h["ports"]) for h in hosts)

    result = {
        "network": network,
        "gateway": gateway,
        "devices": len(hosts),
        "hosts": hosts,
        "total_open_ports": total_ports,
        "status": "completed"
    }

    if display:
        console.print(Panel(
            f"Dispositivos: {len(hosts)}\n"
            f"Portas abertas: {total_ports}\n"
            f"Rede: {network}\n"
            f"Gateway: {gateway or 'Não identificado'}",
            title="SCAN SUMMARY",
            border_style="green",
            expand=False
        ))

    return result


def main():
    return scan_network()


if __name__ == "__main__":
    main()
