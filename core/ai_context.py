import json
import os


class AIContext:

    def __init__(self):
        self.context = {}

        self.storage_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data",
            "ai"
        )

        self.storage_file = os.path.join(
            self.storage_dir,
            "context.json"
        )

        os.makedirs(self.storage_dir, exist_ok=True)
        self.load_context()

    def set_context(self, module, data):
        self.context[module] = data
        self.save_context()

    def get_context(self, module=None):

        if module:
            return self.context.get(module)

        return self.context

    def clear_context(self, module=None):

        if module:
            self.context.pop(module, None)
        else:
            self.context.clear()

        self.save_context()

    def save_context(self):

        try:
            with open(self.storage_file, "w", encoding="utf-8") as file:
                json.dump(
                    self.context,
                    file,
                    indent=4,
                    ensure_ascii=False,
                    default=str
                )

            return True

        except (OSError, TypeError, ValueError):
            return False

    def load_context(self):

        if not os.path.exists(self.storage_file):
            return False

        try:
            with open(self.storage_file, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, dict):
                self.context = data
                return True

        except (OSError, json.JSONDecodeError):
            return False

        return False

    def build_context(self):

        if not self.context:
            return "No reconnaissance data available."

        return json.dumps(
            self.context,
            indent=2,
            ensure_ascii=False,
            default=str
        )

    def get_status(self):

        return {
            "modules": list(self.context.keys()),
            "loaded_modules": len(self.context),
            "storage": self.storage_file,
            "persistent": True
        }
