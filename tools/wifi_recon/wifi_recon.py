#!/usr/bin/env python3

import subprocess
import json

from rich.console import Console
from rich.panel import Panel

console = Console(width=38)


def assess_security(security):

    security = security.upper()

    if not security or security == "[ESS]":
        status = "OPEN - RISK"
        risk = "high"

    elif "WEP" in security or "TKIP" in security:
        status = "LEGACY - WEAK"
        risk = "high"

    elif "WPA3" in security:
        status = "WPA3"
        risk = "low"

    elif "WPA2" in security:
        status = "WPA2 - CHECK"
        risk = "medium"

    else:
        status = "UNKNOWN"
        risk = "unknown"

    if "WPS" in security:
        status += " +WPS"

        if risk == "low":
            risk = "medium"

    return status, risk


def scan_wifi(display=True):

    result = subprocess.run(
        ["termux-wifi-scaninfo"],
        capture_output=True,
        text=True
    )

    try:
        networks = json.loads(result.stdout)

    except json.JSONDecodeError:

        if display:
            console.print("[red]Resposta inválida da API[/red]")

        return None

    if isinstance(networks, dict):
        networks = networks.get("scanResults", [])

    if not isinstance(networks, list):
        networks = []

    if display:
        console.print(Panel(
            "[bold cyan]WIFI RECON[/bold cyan]\n"
            "Wireless Security Scanner",
            border_style="cyan",
            expand=False
        ))

    inventory = []

    for net in networks:

        if not isinstance(net, dict):
            continue

        ssid = net.get("ssid") or "<hidden>"
        security = net.get("capabilities", "").upper()
        rssi = net.get("rssi", "?")

        status, risk = assess_security(security)

        network_data = {
            "ssid": ssid,
            "security": security or "N/A",
            "signal_dbm": rssi,
            "assessment": status,
            "risk": risk,
            "wps": "WPS" in security
        }

        inventory.append(network_data)

        if display:

            content = (
                f"[cyan]SSID:[/cyan] {ssid}\n"
                f"[cyan]SECURITY:[/cyan] {security or 'N/A'}\n"
                f"[cyan]SIGNAL:[/cyan] {rssi} dBm\n"
                f"[cyan]ASSESSMENT:[/cyan] {status}"
            )

            console.print(Panel(
                content,
                border_style="green",
                expand=False
            ))

    result_data = {
        "networks": inventory,
        "total_networks": len(inventory),
        "status": "completed"
    }

    if display:

        if not inventory:
            console.print("[yellow]Nenhuma rede encontrada.[/yellow]")

        console.print(
            f"\n[green]Redes encontradas: {len(inventory)}[/green]"
        )

    return result_data


if __name__ == "__main__":
    scan_wifi()
