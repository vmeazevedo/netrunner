
import subprocess
import json

from rich.console import Console
from rich.panel import Panel

console = Console(width=38)


def scan_wifi():
    result = subprocess.run(
        ["termux-wifi-scaninfo"],
        capture_output=True,
        text=True
    )

    try:
        networks = json.loads(result.stdout)
    except json.JSONDecodeError:
        console.print("[red]Resposta inválida da API[/red]")
        return

    if isinstance(networks, dict):
        networks = networks.get("scanResults", [])

    console.print(Panel(
        "[bold cyan]WIFI RECON[/bold cyan]\n"
        "Wireless Security Scanner",
        border_style="cyan",
        expand=False
    ))

    if not networks:
        console.print("[yellow]Nenhuma rede encontrada.[/yellow]")
        return

    for net in networks:
        if not isinstance(net, dict):
            continue

        ssid = net.get("ssid") or "<hidden>"
        security = net.get("capabilities", "").upper()
        rssi = net.get("rssi", "?")

        if not security or security == "[ESS]":
            status = "[red]OPEN - RISK[/red]"
        elif "WEP" in security or "TKIP" in security:
            status = "[red]LEGACY - WEAK[/red]"
        elif "WPA3" in security:
            status = "[green]WPA3[/green]"
        elif "WPA2" in security:
            status = "[yellow]WPA2 - CHECK[/yellow]"
        else:
            status = "[yellow]UNKNOWN[/yellow]"

        if "WPS" in security:
            status += " [yellow]+WPS[/yellow]"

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

    console.print(
        f"\n[green]Redes encontradas: {len(networks)}[/green]"
    )


if __name__ == "__main__":
    scan_wifi()
