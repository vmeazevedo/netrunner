import atexit
import json
import shutil
import subprocess
import time
import urllib.request
import urllib.error
from datetime import datetime

from core.ai_local import LocalAI
from core.ai_context import AIContext


class AIEngine:

    MODEL = "HauhauCS/Qwen3.5-2B-Uncensored-HauhauCS-Aggressive:Q4_K_M"
    CONTEXT_SIZE = 4096
    MAX_CONTEXT_CHARS = 2000
    HOST = "127.0.0.1"
    PORT = 8080
    SERVER_URL = f"http://{HOST}:{PORT}"

    def __init__(self, mode="AUTO"):
        self.mode = mode.upper()
        self.valid_modes = ["AUTO", "LOCAL", "CLOUD"]

        if self.mode not in self.valid_modes:
            raise ValueError(f"Invalid AI mode: {self.mode}")

        self.local = LocalAI()
        self.context = AIContext()
        self.history = []

        self.server_path = shutil.which("llama-server")
        self.server_process = None
        self.server_log = None

        atexit.register(self.shutdown)

    def get_status(self):
        return {
            "engine": "NETRUNNER NEURAL CORE",
            "mode": self.mode,
            "local": "LLAMA SERVER READY" if self.server_path else "LLAMA SERVER NOT FOUND",
            "model": self.MODEL,
            "cloud": "NOT CONFIGURED",
            "context": self.context.get_status()
        }

    def load_context(self, module, data):
        self.context.set_context(module, data)

    def clear_context(self, module=None):
        self.context.clear_context(module)

    def _server_online(self):
        try:
            with urllib.request.urlopen(
                self.SERVER_URL + "/health",
                timeout=2
            ) as response:
                return response.status == 200
        except Exception:
            return False

    def _ensure_server(self):
        if self._server_online():
            return True

        if not self.server_path:
            raise RuntimeError(
                "llama-server não encontrado. "
                "Verifique se o pacote llama-cpp está instalado."
            )

        if self.server_process and self.server_process.poll() is not None:
            self.server_process = None

        if self.server_process is None:
            self.server_log = open(
                "logs/netrunner-llama-server.log",
                "a",
                buffering=1
            )

            command = [
                self.server_path,
                "-hf", self.MODEL,
                "-c", str(self.CONTEXT_SIZE),
                "--host", self.HOST,
                "--port", str(self.PORT),
                "--no-mmproj",
                "--reasoning-format", "none"
            ]

            self.server_process = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=self.server_log,
                stderr=subprocess.STDOUT
            )

        start = time.monotonic()

        while time.monotonic() - start < 300:
            if self._server_online():
                return True

            if self.server_process.poll() is not None:
                raise RuntimeError(
                    "llama-server encerrou durante a inicialização. "
                    "Consulte /tmp/netrunner-llama-server.log"
                )

            time.sleep(1)

        raise TimeoutError(
            "O modelo demorou mais de 5 minutos para inicializar."
        )

    def ask(self, prompt, context=None):
        if not prompt or not prompt.strip():
            return "ERROR: Empty prompt."

        current_context = self.context.get_context()

        if context:
            current_context.update(context)

        if self.mode == "CLOUD":
            return self.ask_cloud(prompt, current_context)

        return self.ask_local(prompt, current_context)

    def ask_local(self, prompt, context=None):
        try:
            self._ensure_server()

            now = datetime.now().astimezone()

            system_info = (
                f"Data e hora atuais: {now.strftime('%d/%m/%Y %H:%M:%S %z')}\n"
                "Você é o NETRUNNER, um assistente de IA local. "
                "Responda em português brasileiro. "
                "Seja natural, direto e útil. "
                "Entenda perguntas comuns e conceitos. "
                "Não invente informações nem confunda nomes próprios "
                "com contas, senhas ou sistemas de autenticação."
            )

            context_text = json.dumps(
                context or {},
                ensure_ascii=False,
                default=str
            )[:self.MAX_CONTEXT_CHARS]

            history_text = ""

            for item in self.history[-3:]:
                history_text += (
                    f"\nUsuário: {item['user']}\n"
                    f"NETRUNNER: {item['assistant']}\n"
                )

            full_prompt = (
                f"{system_info}\n\n"
                f"CONTEXTO NETRUNNER:\n{context_text}\n\n"
                f"HISTÓRICO:\n{history_text}\n\n"
                f"Usuário: {prompt}\n"
                "NETRUNNER:"
            )

            payload = {
                "prompt": full_prompt,
                "n_predict": 512,
                "temperature": 0.7,
                "stop": ["\nUsuário:", "\nNETRUNNER:"]
            }

            request = urllib.request.Request(
                self.SERVER_URL + "/completion",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(request, timeout=300) as response:
                result = json.loads(response.read().decode("utf-8"))

            output = result.get("content", "").strip()

            if not output:
                return "O modelo executou, mas retornou resposta vazia."

            if "</think>" in output:
                output = output.rsplit("</think>", 1)[1].strip()

            if not output:
                return "O modelo não gerou uma resposta utilizável."

            self.history.append({
                "user": prompt,
                "assistant": output
            })

            self.history = self.history[-8:]

            return output

        except urllib.error.URLError as error:
            return f"ERRO DE COMUNICAÇÃO COM NEURAL CORE: {error}"

        except Exception as error:
            return f"ERRO NO NEURAL CORE: {error}"

    def ask_cloud(self, prompt, context=None):
        return "CLOUD AI NOT CONFIGURED."

    def shutdown(self):
        if self.server_process and self.server_process.poll() is None:
            self.server_process.terminate()

            try:
                self.server_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.server_process.kill()
                self.server_process.wait()

        if self.server_log:
            self.server_log.close()
            self.server_log = None
