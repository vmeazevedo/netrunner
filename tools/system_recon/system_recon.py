
#!/usr/bin/env python3

import os
import platform
import shutil
import subprocess
import time
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console(width=38)


def run_command(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.stdout.strip()
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None


def get_cpu():
    cores = os.cpu_count() or 0
    architecture = platform.machine()

    try:
        with open("/proc/stat") as file:
            line = file.readline().split()

        values = list(map(int, line[1:]))
        idle = values[3] + values[4]
        total = sum(values)

        time.sleep(0.5)

        with open("/proc/stat") as file:
            line = file.readline().split()

        values2 = list(map(int, line[1:]))
        idle2 = values2[3] + values2[4]
        total2 = sum(values2)

        delta_total = total2 - total
        delta_idle = idle2 - idle

        usage = (
            100 * (delta_total - delta_idle) / delta_total
            if delta_total else 0
        )

    except (OSError, ValueError, IndexError):
        usage = None

    return cores, architecture, usage


def get_memory():
    info = {}

    try:
        with open("/proc/meminfo") as file:
            for line in file:
                key, value = line.split(":", 1)
                info[key] = int(value.strip().split()[0])

        total = info["MemTotal"]
        available = info.get("MemAvailable", 0)
        used = total - available

        return total, used, available

    except (OSError, KeyError, ValueError):
        return None, None, None


def get_storage():
    try:
        usage = shutil.disk_usage(Path.home())

        return (
            usage.total,
            usage.used,
            usage.free
        )

    except OSError:
        return None, None, None


def get_battery():
    output = run_command(["termux-battery-status"])

    if not output:
        return None

    try:
        import json
        data = json.loads(output)

        return {
            "percentage": data.get("percentage"),
            "status": data.get("status"),
            "temperature": data.get("temperature"),
            "health": data.get("health"),
        }

    except (ValueError, TypeError):
        return None


def get_system():
    android = run_command(["getprop", "ro.build.version.release"])
    sdk = run_command(["getprop", "ro.build.version.sdk"])
    manufacturer = run_command(["getprop", "ro.product.manufacturer"])
    model = run_command(["getprop", "ro.product.model"])
    kernel = platform.release()

    try:
        with open("/proc/uptime") as file:
            seconds = int(float(file.readline().split()[0]))

        uptime = time.strftime(
            "%d days, %H:%M:%S",
            time.gmtime(seconds)
        )

    except (OSError, ValueError, IndexError):
        uptime = "Unavailable"

    return {
        "android": android or "Unavailable",
        "sdk": sdk or "Unavailable",
        "manufacturer": manufacturer or "Unavailable",
        "model": model or "Unavailable",
        "kernel": kernel,
        "uptime": uptime,
    }


def get_network():
    output = run_command(["ip", "-brief", "addr"])

    if not output:
        return ["Network information unavailable"]

    interfaces = []

    for line in output.splitlines():
        interfaces.append(line)

    return interfaces or ["No interfaces found"]


def get_processes():
    output = run_command(["ps", "-A"])

    if not output:
        return ["Process list unavailable"]

    lines = output.splitlines()

    return lines[:9]


def format_bytes(value):
    if value is None:
        return "Unavailable"

    size = float(value)

    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"

        size /= 1024

    return f"{size:.1f} PB"


def show_cpu():
    cores, architecture, usage = get_cpu()

    usage_text = (
        f"{usage:.1f}%"
        if usage is not None else "Unavailable"
    )

    content = (
        f"[cyan]Architecture:[/cyan] {architecture}\n"
        f"[cyan]CPU cores:[/cyan] {cores}\n"
        f"[cyan]CPU usage:[/cyan] {usage_text}"
    )

    console.print(Panel(
        content,
        title="CPU",
        border_style="green",
        expand=False
    ))


def show_memory():
    total, used, available = get_memory()

    content = (
        f"[cyan]Total:[/cyan] {format_bytes(total * 1024 if total is not None else None)}\n"
        f"[cyan]Used:[/cyan] {format_bytes(used * 1024 if used is not None else None)}\n"
        f"[cyan]Available:[/cyan] {format_bytes(available * 1024 if available is not None else None)}"
    )

    console.print(Panel(
        content,
        title="MEMORY",
        border_style="green",
        expand=False
    ))


def show_storage():
    total, used, free = get_storage()

    content = (
        f"[cyan]Total:[/cyan] {format_bytes(total)}\n"
        f"[cyan]Used:[/cyan] {format_bytes(used)}\n"
        f"[cyan]Free:[/cyan] {format_bytes(free)}"
    )

    console.print(Panel(
        content,
        title="STORAGE",
        border_style="green",
        expand=False
    ))


def show_battery():
    battery = get_battery()

    if battery is None:
        content = (
            "[yellow]Battery API unavailable.[/yellow]\n"
            "Install Termux:API and grant permissions."
        )

    else:
        content = (
            f"[cyan]Level:[/cyan] {battery['percentage']}%\n"
            f"[cyan]Status:[/cyan] {battery['status']}\n"
            f"[cyan]Temperature:[/cyan] {battery['temperature']} °C\n"
            f"[cyan]Health:[/cyan] {battery['health']}"
        )

    console.print(Panel(
        content,
        title="BATTERY",
        border_style="green",
        expand=False
    ))


def show_system():
    system = get_system()

    content = (
        f"[cyan]Device:[/cyan] {system['manufacturer']} {system['model']}\n"
        f"[cyan]Android:[/cyan] {system['android']}\n"
        f"[cyan]SDK:[/cyan] {system['sdk']}\n"
        f"[cyan]Kernel:[/cyan] {system['kernel']}\n"
        f"[cyan]Uptime:[/cyan] {system['uptime']}"
    )

    console.print(Panel(
        content,
        title="SYSTEM",
        border_style="green",
        expand=False
    ))


def show_network():
    interfaces = get_network()

    content = "\n".join(interfaces)

    console.print(Panel(
        content,
        title="NETWORK INTERFACES",
        border_style="green",
        expand=False
    ))


def show_processes():
    processes = get_processes()

    content = "\n".join(processes)

    console.print(Panel(
        content,
        title="RUNNING PROCESSES",
        border_style="green",
        expand=False
    ))


def main():
    console.print(Panel(
        "[bold cyan]SYSTEM RECON[/bold cyan]\n"
        "Android System Diagnostics",
        border_style="cyan",
        expand=False
    ))

    show_system()
    show_cpu()
    show_memory()
    show_storage()
    show_battery()
    show_network()
    show_processes()

    console.print(Panel(
        "[bold green]System inspection completed.[/bold green]",
        title="SCAN SUMMARY",
        border_style="green",
        expand=False
    ))


if __name__ == "__main__":
    main()
