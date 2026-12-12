#!/usr/bin/env python3

import subprocess
import threading
from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import (
    Header,
    Footer,
    Button,
    Select,
    RichLog,
    Static,
    Input,
)

from core.ai_engine import AIEngine
from tools.net_recon.net_recon import scan_network
from tools.wifi_recon.wifi_recon import scan_wifi
from tools.dns_recon.dns_recon import scan_domain


BASE_DIR = Path(__file__).resolve().parent

TOOLS = {
    "wifi": {
        "name": "WiFi Recon",
        "path": BASE_DIR / "tools" / "wifi_recon" / "wifi_recon.py",
    },
    "net": {
        "name": "Net Recon",
        "path": BASE_DIR / "tools" / "net_recon" / "net_recon.py",
    },
    "news": {
        "name": "News Recon",
        "path": BASE_DIR / "tools" / "news_recon" / "news_recon.py",
    },
    "dns": {
        "name": "DNS Recon",
        "path": BASE_DIR / "tools" / "dns_recon" / "dns_recon.py",
    },
    "system": {
        "name": "System Recon",
        "path": BASE_DIR / "tools" / "system_recon" / "system_recon.py",
    },
}


class NetRunner(App):

    TITLE = "NETRUNNER"
    SUB_TITLE = "LOCAL OPERATIONS CONSOLE"

    CSS = """
    Screen {
        background: #080d12;
    }

    #banner {
        height: 3;
        content-align: center middle;
        color: #00ff9c;
        text-style: bold;
        border: round #08734d;
        margin: 0 1;
    }

    #layout {
        height: 1fr;
        width: 100%;
    }

    #menu {
        width: 100%;
        height: auto;
        max-height: 28;
        overflow-y: auto;
        border: round #08734d;
        padding: 0 1;
        margin: 0 1;
    }

    #menu-title, #ai-title {
        color: #00ff9c;
        text-style: bold;
        height: 1;
    }

    #tool, #network, #prompt {
        width: 100%;
        margin-bottom: 1;
    }

    #buttons {
        width: 100%;
        height: 3;
        align: center middle;
    }

    #buttons Button {
        width: 1fr;
        min-width: 8;
        margin: 0 1;
    }

    #ai-buttons {
        width: 100%;
        height: 3;
        align: center middle;
    }

    #ai-buttons Button {
        width: 1fr;
        min-width: 8;
        margin: 0 1;
    }

    #status {
        height: 1;
        color: #00ff9c;
        margin-top: 1;
    }

    #console {
        height: 1fr;
        min-height: 5;
        border: round #08734d;
        padding: 0 1;
        margin: 0 1;
    }

    #console-title {
        height: 1;
        color: #00ff9c;
        text-style: bold;
    }

    #output {
        height: 1fr;
        background: #05090c;
        scrollbar-color: #08734d;
    }
    """

    BINDINGS = [
        ("ctrl+q", "quit", "Sair"),
    ]

    def __init__(self):
        super().__init__()
        self.process = None
        self.running = False
        self.ai = AIEngine("AUTO")

    def compose(self) -> ComposeResult:

        yield Header()

        yield Static(
            "N E T R U N N E R  //  SYSTEM READY",
            id="banner"
        )

        with Vertical(id="layout"):

            with Vertical(id="menu"):

                yield Static(
                    "TOOL SELECTION",
                    id="menu-title"
                )

                yield Select(
                    [
                        ("WiFi Recon", "wifi"),
                        ("Net Recon", "net"),
                        ("News Recon", "news"),
                        ("DNS Recon", "dns"),
                        ("System Recon", "system"),
                    ],
                    value="wifi",
                    id="tool"
                )

                yield Input(
                    value="",
                    placeholder="Network CIDR / Domain",
                    id="network"
                )

                with Horizontal(id="buttons"):
                    yield Button(
                        "EXECUTE",
                        id="run",
                        variant="success"
                    )

                    yield Button(
                        "STOP",
                        id="stop",
                        variant="error"
                    )

                    yield Button(
                        "CLEAR",
                        id="clear"
                    )

                    yield Button(
                        "EXIT",
                        id="exit",
                        variant="warning"
                    )

                yield Static(
                    "NEURAL CORE // OFFLINE",
                    id="ai-title"
                )

                yield Input(
                    placeholder="Digite sua pergunta para a IA...",
                    id="prompt"
                )

                with Horizontal(id="ai-buttons"):
                    yield Button(
                        "ASK AI",
                        id="ask",
                        variant="success"
                    )

                    yield Button(
                        "AI STATUS",
                        id="ai-status"
                    )

                    yield Button(
                        "CLEAR CTX",
                        id="clear-context",
                        variant="warning"
                    )

                yield Static(
                    "STATUS: IDLE",
                    id="status"
                )

            with Vertical(id="console"):

                yield Static(
                    "OPERATION CONSOLE",
                    id="console-title"
                )

                yield RichLog(
                    id="output",
                    wrap=True,
                    markup=True,
                    highlight=True
                )

        yield Footer()

    def on_mount(self):
        self.write_log("[bold green]NETRUNNER initialized.[/bold green]")
        self.write_log("[bold green]NEURAL CORE ONLINE.[/bold green]")
        self.write_log("Select a tool or ask the Neural Core.")

    def write_log(self, message):
        self.query_one("#output", RichLog).write(message)

    def set_status(self, message):
        self.query_one("#status", Static).update(
            f"STATUS: {message}"
        )

    def on_button_pressed(self, event):

        button = event.button.id

        if button == "run":
            self.start_tool()

        elif button == "stop":
            self.stop_tool()

        elif button == "clear":
            self.query_one("#output", RichLog).clear()
            self.set_status("IDLE")

        elif button == "exit":
            self.stop_tool()
            self.exit()

        elif button == "ask":
            self.ask_ai()

        elif button == "ai-status":
            self.show_ai_status()

        elif button == "clear-context":
            self.ai.clear_context()
            self.write_log(
                "[yellow]NEURAL CORE: Contexto apagado.[/yellow]"
            )

    def ask_ai(self):

        prompt = self.query_one("#prompt", Input).value.strip()

        if not prompt:
            self.write_log("[yellow]Digite uma pergunta.[/yellow]")
            return

        response = self.ai.ask(prompt)

        self.write_log(f"\n[bold cyan]YOU:[/bold cyan] {prompt}")
        self.write_log(f"[bold green]NEURAL CORE:[/bold green] {response}")

        self.query_one("#prompt", Input).value = ""

    def show_ai_status(self):

        status = self.ai.get_status()

        self.write_log("\n[bold cyan]NEURAL CORE STATUS[/bold cyan]")

        for key, value in status.items():
            self.write_log(f"{key}: {value}")

    def start_tool(self):

        if self.running:
            self.write_log(
                "[yellow]Uma ferramenta já está em execução.[/yellow]"
            )
            return

        selected = self.query_one("#tool", Select).value

        if selected not in TOOLS:
            self.write_log("[red]Ferramenta inválida.[/red]")
            return

        tool = TOOLS[selected]
        network = self.query_one("#network", Input).value.strip()

        if not tool["path"].exists():
            self.write_log(
                f"[red]Arquivo não encontrado: {tool['path']}[/red]"
            )
            return

        if selected in ("net", "dns") and not network:
            self.write_log(
                "[yellow]Informe a rede CIDR ou domínio antes de executar.[/yellow]"
            )
            return

        self.running = True
        self.query_one("#output", RichLog).clear()

        self.write_log(
            f"[bold cyan]NETRUNNER // {tool['name']}[/bold cyan]"
        )
        self.write_log("[yellow]Starting operation...[/yellow]\n")

        self.set_status(f"RUNNING - {tool['name']}")

        thread = threading.Thread(
            target=self.run_process,
            args=(tool, selected, network),
            daemon=True
        )

        thread.start()

    def run_process(self, tool, selected, network):

        try:

            # NET RECON
            if selected == "net":

                self.call_from_thread(
                    self.write_log,
                    "[cyan]Executando reconhecimento de rede...[/cyan]"
                )

                result = scan_network(
                    network=network,
                    display=False
                )

                if result:

                    self.ai.load_context("network_recon", result)

                    self.call_from_thread(
                        self.write_log,
                        "[bold green]NET RECON concluído.[/bold green]"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"Rede: {result['network']}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"Gateway: {result['gateway'] or 'Não identificado'}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"Dispositivos: {result['devices']}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"Portas abertas: {result['total_open_ports']}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        "[bold green]Resultado carregado no Neural Core.[/bold green]"
                    )

                else:
                    self.call_from_thread(
                        self.write_log,
                        "[yellow]Net Recon não retornou resultados.[/yellow]"
                    )

            # WIFI RECON
            elif selected == "wifi":

                self.call_from_thread(
                    self.write_log,
                    "[cyan]Executando reconhecimento Wi-Fi...[/cyan]"
                )

                result = scan_wifi(display=False)

                if result:

                    self.ai.load_context("wifi_recon", result)

                    networks = result["networks"]

                    high_risk = sum(
                        1 for net in networks
                        if net["risk"] == "high"
                    )

                    medium_risk = sum(
                        1 for net in networks
                        if net["risk"] == "medium"
                    )

                    self.call_from_thread(
                        self.write_log,
                        "[bold green]WIFI RECON concluído.[/bold green]"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"Redes encontradas: {result['total_networks']}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"Riscos altos: {high_risk}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"Riscos médios: {medium_risk}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        "[bold green]Resultado carregado no Neural Core.[/bold green]"
                    )

                else:
                    self.call_from_thread(
                        self.write_log,
                        "[yellow]WiFi Recon não retornou resultados.[/yellow]"
                    )

            # DNS RECON
            elif selected == "dns":

                self.call_from_thread(
                    self.write_log,
                    "[cyan]Executando reconhecimento DNS...[/cyan]"
                )

                result = scan_domain(
                    domain=network,
                    display=False
                )

                if result and result["status"] == "completed":

                    self.ai.load_context("dns_recon", result)

                    self.call_from_thread(
                        self.write_log,
                        "[bold green]DNS RECON concluído.[/bold green]"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"Domínio: {result['domain']}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"Registros encontrados: {result['total_records']}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"SPF: {'FOUND' if result['spf'] else 'NOT FOUND'}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"DMARC: {'FOUND' if result['dmarc'] else 'NOT FOUND'}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        f"Erros de consulta: {len(result['errors'])}"
                    )

                    self.call_from_thread(
                        self.write_log,
                        "[bold green]Resultado carregado no Neural Core.[/bold green]"
                    )

                elif result:
                    self.call_from_thread(
                        self.write_log,
                        f"[yellow]Domínio não encontrado: {result['domain']}[/yellow]"
                    )

                else:
                    self.call_from_thread(
                        self.write_log,
                        "[yellow]DNS Recon não retornou resultados.[/yellow]"
                    )

            # OUTROS MÓDULOS
            else:

                process = subprocess.Popen(
                    ["python", str(tool["path"])],
                    cwd=str(BASE_DIR),
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )

                self.process = process

                process.stdin.close()

                for line in process.stdout:
                    if not self.running:
                        break

                    self.call_from_thread(
                        self.write_log,
                        line.rstrip()
                    )

                return_code = process.wait()

                if return_code == 0:
                    self.call_from_thread(
                        self.write_log,
                        "\n[bold green]Operation completed.[/bold green]"
                    )
                else:
                    self.call_from_thread(
                        self.write_log,
                        f"\n[bold red]Process finished with code {return_code}.[/bold red]"
                    )

        except Exception as error:

            self.call_from_thread(
                self.write_log,
                f"[red]Error: {error}[/red]"
            )

        finally:

            self.process = None
            self.running = False

            self.call_from_thread(
                self.set_status,
                "IDLE"
            )

    def stop_tool(self):

        if self.process and self.running:
            self.write_log("[yellow]Stopping operation...[/yellow]")

            try:
                self.process.terminate()
            except Exception:
                pass

            self.set_status("STOPPING")

        else:
            self.set_status("IDLE")


if __name__ == "__main__":
    NetRunner().run()
