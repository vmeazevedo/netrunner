#!/usr/bin/env python3
from rich.console import Console
from rich.prompt import Prompt
from rich.text import Text

from core.ai_engine import AIEngine
from core.ui import clear_screen
from tools.dns_recon.dns_recon import scan_domain


console = Console()
ai = AIEngine("AUTO")


LOGO = r"""
███╗   ██╗███████╗████████╗██████╗ ██╗   ██╗███╗   ██╗███╗   ██╗███████╗██████╗
████╗  ██║██╔════╝╚══██╔══╝██╔══██╗██║   ██║████╗  ██║████╗  ██║██╔════╝██╔══██╗
██╔██╗ ██║█████╗     ██║   ██████╔╝██║   ██╗██╔██╗ ██║██╔██╗ ██║█████╗  ██████╔╝
██║╚██╗██║██╔══╝     ██║   ██╔══██╗██║   ██║██║╚██╗██║██║╚██╗██║██╔══╝  ██╔══██╗
██║ ╚████║███████╗   ██║   ██║  ██║╚██████╔╝██║ ╚████║██║ ╚████║███████╗██║  ██║
╚═╝  ╚═══╝╚══════╝   ╚═╝   ╚═╝  ╚═╝ ╚═════╝  ╚═╝  ╚═══╝╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝
"""


def banner():
    clear_screen()
    console.print(Text(LOGO, style="bold cyan", justify="center"))
    console.print(
        "[dim cyan]                         NEURAL SYSTEM ONLINE[/dim cyan]\n"
    )


def world_intel():
    from tools.news_recon.news_recon import main
    main()
    Prompt.ask("\n[dim]Press ENTER to return to command deck[/dim]")


def domain_intel():
    domain = Prompt.ask("\n[cyan]Target domain[/cyan]").strip()

    if not domain:
        console.print("[yellow]No domain specified.[/yellow]")
        Prompt.ask("\n[dim]Press ENTER to return[/dim]")
        return

    console.print("\n[cyan]Running domain intelligence scan...[/cyan]\n")

    result = scan_domain(domain=domain)

    if result and result["status"] == "completed":
        ai.load_context("dns_recon", result)

        from rich.panel import Panel

        console.print(Panel(
            f"[green]DOMAIN INTEL COMPLETE[/green]\n"
            f"Domain: {result['domain']}\n"
            f"Records: {result['total_records']}\n"
            f"SPF: {'FOUND' if result['spf'] else 'NOT FOUND'}\n"
            f"DMARC: {'FOUND' if result['dmarc'] else 'NOT FOUND'}",
            border_style="green"
        ))

    elif result:
        console.print("[yellow]Domain not found.[/yellow]")

    Prompt.ask("\n[dim]Press ENTER to return to command deck[/dim]")


def system_diagnostics():
    status = ai.get_status()

    console.print("\n[bold green]SYSTEM DIAGNOSTICS[/bold green]")

    for key, value in status.items():
        console.print(f"[cyan]{key}[/cyan]: {value}")

    Prompt.ask("\n[dim]Press ENTER to return to command deck[/dim]")


def main():
    while True:
        banner()

        console.print("[bold white]COMMAND DECK[/bold white]\n")
        console.print("[cyan][1][/cyan] WORLD INTEL")
        console.print("[cyan][2][/cyan] DOMAIN INTEL")
        console.print("[cyan][3][/cyan] SYSTEM DIAGNOSTICS")
        console.print("[red][0][/red] DISCONNECT\n")

        choice = Prompt.ask(
            "[bold green]BLACKBOX[/bold green]",
            choices=["0", "1", "2", "3"],
            default="1"
        )

        if choice == "0":
            clear_screen()
            console.print(Text(LOGO, style="bold cyan", justify="center"))
            console.print("\n[green]NETRUNNER DISCONNECTED.[/green]\n")
            break

        clear_screen()

        if choice == "1":
            world_intel()
        elif choice == "2":
            domain_intel()
        elif choice == "3":
            system_diagnostics()


if __name__ == "__main__":
    main()
