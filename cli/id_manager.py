import os
import yaml
import re
from rich.console import Console
from cli.constants import CONTENT_DIR

console = Console()


class IdManager:
    def __init__(self):
        self.max_ids = self._initialize_max_ids()

    def _initialize_max_ids(self) -> dict[str, int]:
        max_ids = {}
        if not os.path.exists(CONTENT_DIR):
            return max_ids
        for content_type in os.listdir(CONTENT_DIR):
            content_type_dir = os.path.join(CONTENT_DIR, content_type)
            if os.path.isdir(content_type_dir):
                max_ids[content_type] = self._get_max_id_for_dir(
                    content_type_dir
                )
        return max_ids

    def _get_max_id_for_dir(self, directory: str) -> int:
        max_id = 0
        if not os.path.exists(directory):
            return max_id
        for filename in os.listdir(directory):
            if filename.endswith(".yaml"):
                file_path = os.path.join(directory, filename)
                with open(file_path, "r") as f:
                    data = yaml.safe_load(f)
                
                if not isinstance(data, dict):
                    continue # Skip this file if it's not a dictionary
                if data and "id" in data and isinstance(data["id"], int):
                    max_id = max(max_id, data["id"])
        return max_id

    def get_next_id(self, content_type: str) -> int:
        if content_type not in self.max_ids:
            self.max_ids[content_type] = self._get_max_id_for_dir(
                os.path.join(CONTENT_DIR, content_type)
            )
        self.max_ids[content_type] += 1
        return self.max_ids[content_type]


def slugify(text: str) -> str:
    text = text.lower().replace(" ", "-")
    text = re.sub(r"[^a-z0-9-]+", "", text)
    return text.strip("-")


id_manager = IdManager()
