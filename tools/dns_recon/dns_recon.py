
#!/usr/bin/env python3

import dns.resolver
import dns.exception

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console(width=38)

resolver = dns.resolver.Resolver(configure=False)
resolver.nameservers = ["8.8.8.8", "1.1.1.1"]
resolver.timeout = 3
resolver.lifetime = 6

RECORDS = ["A", "AAAA", "MX", "NS", "CNAME", "TXT"]


def query_dns(domain, record):

    try:
        answers = resolver.resolve(
            domain,
            record,
            lifetime=6
        )

        return [str(answer) for answer in answers]

    except dns.resolver.NXDOMAIN:
        return None

    except dns.resolver.NoAnswer:
        return []

    except dns.exception.Timeout:
        return "TIMEOUT"

    except dns.exception.DNSException:
        return "ERROR"


def analyze_security(txt_records, domain):

    spf = any(
        "v=spf1" in record.lower()
        for record in txt_records
    )

    dmarc_records = query_dns(
        f"_dmarc.{domain}",
        "TXT"
    )

    dmarc = (
        isinstance(dmarc_records, list)
        and any(
            "v=dmarc1" in record.lower()
            for record in dmarc_records
        )
    )

    console.print("\n[bold cyan]EMAIL SECURITY[/bold cyan]")

    console.print(
        f"SPF: {'[green]FOUND[/green]' if spf else '[red]NOT FOUND[/red]'}"
    )

    console.print(
        f"DMARC: {'[green]FOUND[/green]' if dmarc else '[red]NOT FOUND[/red]'}"
    )

    return spf, dmarc


def scan_domain(domain):

    console.print(Panel(
        "[bold cyan]DNS RECON[/bold cyan]\n"
        "Domain Intelligence Scanner",
        border_style="cyan",
        expand=False
    ))

    console.print(f"[cyan]Target:[/cyan] {domain}\n")

    results = {}
    errors = []

    for record in RECORDS:

        console.print(
            f"[yellow][*] Querying {record}...[/yellow]"
        )

        answers = query_dns(domain, record)

        if answers is None:
            console.print("[red]Domain does not exist.[/red]")
            return

        if isinstance(answers, str):
            errors.append(record)

        results[record] = answers

    table = Table(
        title="DNS RECORDS",
        show_header=True,
        header_style="bold cyan",
        expand=True
    )

    table.add_column("TYPE", width=7)
    table.add_column("VALUE", overflow="fold")

    for record, answers in results.items():

        if answers == "TIMEOUT":
            table.add_row(record, "[red]TIMEOUT[/red]")

        elif answers == "ERROR":
            table.add_row(record, "[red]QUERY ERROR[/red]")

        elif not answers:
            table.add_row(
                record,
                "[dim]No records found[/dim]"
            )

        else:
            for answer in answers:
                table.add_row(record, answer)

    console.print(table)

    txt_records = results.get("TXT", [])

    if not isinstance(txt_records, list):
        txt_records = []

    spf, dmarc = analyze_security(
        txt_records,
        domain
    )

    total = sum(
        len(values)
        for values in results.values()
        if isinstance(values, list)
    )

    console.print(Panel(
        f"Domain: {domain}\n"
        f"Records found: {total}\n"
        f"SPF: {'YES' if spf else 'NO'}\n"
        f"DMARC: {'YES' if dmarc else 'NO'}\n"
        f"Query errors: {len(errors)}",
        title="SCAN SUMMARY",
        border_style="green",
        expand=False
    ))


def main():

    domain = input(
        "\nEnter domain (example.com): "
    ).strip().lower()

    domain = domain.removeprefix("https://")
    domain = domain.removeprefix("http://")
    domain = domain.split("/")[0].split(":")[0]

    if not domain or "." not in domain:
        console.print("[red]Invalid domain.[/red]")
        return

    scan_domain(domain)


if __name__ == "__main__":
    main()
