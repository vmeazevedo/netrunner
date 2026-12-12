
from core.ai_local import LocalAI
from core.ai_context import AIContext


class AIEngine:

    def __init__(self, mode="AUTO"):
        self.mode = mode.upper()
        self.valid_modes = ["AUTO", "LOCAL", "CLOUD"]

        if self.mode not in self.valid_modes:
            raise ValueError(f"Invalid AI mode: {self.mode}")

        self.local = LocalAI()
        self.context = AIContext()

    def get_status(self):
        return {
            "engine": "NETRUNNER NEURAL CORE",
            "mode": self.mode,
            "local": self.local.get_status()["status"],
            "cloud": "NOT CONFIGURED",
            "context": self.context.get_status()
        }

    def load_context(self, module, data):
        self.context.set_context(module, data)

    def clear_context(self, module=None):
        self.context.clear_context(module)

    def ask(self, prompt, context=None):

        if not prompt or not prompt.strip():
            return "ERROR: Empty prompt."

        current_context = self.context.get_context()

        if context:
            current_context.update(context)

        if self.mode == "LOCAL":
            return self.ask_local(prompt, current_context)

        if self.mode == "CLOUD":
            return self.ask_cloud(prompt, current_context)

        if self.mode == "AUTO":
            return self.ask_local(prompt, current_context)

    def ask_local(self, prompt, context=None):
        return self.local.ask(prompt, context)

    def ask_cloud(self, prompt, context=None):
        return "CLOUD AI NOT CONFIGURED."

