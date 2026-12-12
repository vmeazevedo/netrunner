#!/usr/bin/env python3

import feedparser
import urllib.parse
import urllib.request
import sqlite3
import re
import html
import time

from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich import box

from core.ui import clear_screen

console = Console(width=38)

BASE = Path(__file__).resolve().parents[2]
DB = BASE / "data" / "news_recon" / "news_recon.db"

MAX_NEWS = 5

CATEGORIES = {
    "INTELIGENCIA ARTIFICIAL": [
        "inteligência artificial OR generative AI",
        "OpenAI OR Anthropic OR Google Gemini",
    ],
    "TECNOLOGIA": [
        "tecnologia OR semicondutores OR cloud computing",
        "software OR hardware OR tecnologia empresas",
    ],
    "ECONOMIA": [
        "economia Brasil OR inflação OR taxa Selic",
        "economia mundial OR bancos centrais OR comércio global",
    ],
    "MUNDO": [
        "geopolítica OR diplomacia OR relações internacionais",
        "conflitos internacionais OR política mundial",
    ],
    "CIBERSEGURANÇA": [
        "cibersegurança OR ransomware OR ataques hackers",
        "vulnerabilidades CVE OR data breach OR cybersecurity",
    ],
}


def init_db():
    DB.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(DB))

    conn.execute("""
        CREATE TABLE IF NOT EXISTS news (
            url TEXT PRIMARY KEY,
            title TEXT,
            category TEXT,
            first_seen TEXT
        )
    """)

    conn.commit()
    return conn


def clean_text(value):
    value = html.unescape(value or "")
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def fetch_news(query):
    encoded = urllib.parse.quote_plus(query)

    url = (
        "https://news.google.com/rss/search?q="
        f"{encoded}&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            feed = feedparser.parse(response.read())

        return feed.entries

    except Exception as error:
        console.print(
            f"[yellow]Falha na coleta: {error}[/yellow]"
        )
        return []


def get_date(entry):
    published = entry.get("published_parsed")

    if published:
        return datetime.fromtimestamp(time.mktime(published))

    return datetime.min


def get_source(entry):
    source = entry.get("source", {})
    return source.get("title", "Fonte não identificada")


def collect_category(category, queries):
    results = []
    seen = set()

    for query in queries:
        entries = fetch_news(query)

        for entry in entries:
            title = clean_text(entry.get("title"))

            if not title:
                continue

            link = entry.get("link", "")
            normalized = title.lower()

            if normalized in seen or not link:
                continue

            seen.add(normalized)

            results.append({
                "title": title,
                "summary": clean_text(entry.get("summary")),
                "link": link,
                "source": get_source(entry),
                "date": get_date(entry),
                "category": category,
            })

    results.sort(
        key=lambda item: item["date"],
        reverse=True
    )

    return results[:MAX_NEWS]


def save_history(conn, news):
    for item in news:
        conn.execute("""
            INSERT OR IGNORE INTO news
            (url, title, category, first_seen)
            VALUES (?, ?, ?, ?)
        """, (
            item["link"],
            item["title"],
            item["category"],
            datetime.now().isoformat(timespec="seconds")
        ))

    conn.commit()


def display_category(category, news, conn):
    console.print()

    console.print(Panel(
        f"[bold white]{category}[/bold white]",
        border_style="cyan",
        box=box.ROUNDED,
        expand=False
    ))

    if not news:
        console.print("[yellow]Nenhuma notícia encontrada.[/yellow]")
        return

    for index, item in enumerate(news, 1):
        cursor = conn.execute(
            "SELECT 1 FROM news WHERE url = ?",
            (item["link"],)
        )

        is_new = cursor.fetchone() is None

        date = (
            item["date"].strftime("%d/%m %H:%M")
            if item["date"] != datetime.min
            else "Data indisponível"
        )

        console.print(
            f"\n[bold cyan]{index:02d}.[/bold cyan] "
            f"[bold]{item['title']}[/bold]"
        )

        if is_new:
            console.print("[green]● NOVA[/green]", end=" ")

        console.print(
            f"[dim]{item['source']} | {date}[/dim]"
        )

        if item["summary"]:
            summary = item["summary"][:300]
            console.print(f"\n{summary}")

        console.print(
            f"\n[link={item['link']}]"
            "[bold blue underline]↗ Ler notícia[/bold blue underline]"
            "[/link]"
        )

        save_history(conn, [item])


def main():
    conn = init_db()

    clear_screen()

    console.print(Panel(
        "[bold cyan]WORLD INTEL[/bold cyan]\n"
        "DAILY INTELLIGENCE SCANNER\n"
        "Tecnologia | IA | Economia | Mundo",
        border_style="cyan",
        box=box.DOUBLE,
        expand=False
    ))

    console.print(
        f"[dim]Coleta iniciada: "
        f"{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}[/dim]"
    )

    total = 0

    for category, queries in CATEGORIES.items():
        console.print(
            f"\n[yellow]>> Investigando {category}...[/yellow]"
        )

        news = collect_category(category, queries)

        display_category(category, news, conn)

        total += len(news)

    console.print()

    console.print(Panel(
        f"[bold green]SCAN FINALIZADO[/bold green]\n"
        f"Notícias coletadas: {total}\n"
        f"Histórico: news_recon.db",
        border_style="green",
        expand=False
    ))

    conn.close()


if __name__ == "__main__":
    main()
