import json
from pathlib import Path

MEMORY_PATH = Path("data/l0_memory.json")

class L0Memory:
    def __init__(self):
        if not MEMORY_PATH.exists():
            MEMORY_PATH.write_text("[]", encoding="utf-8")

    def load(self):
        return json.loads(MEMORY_PATH.read_text(encoding="utf-8"))

    def add(self, entry: dict):
        memory = self.load()
        memory.append(entry)
        MEMORY_PATH.write_text(
            json.dumps(memory, indent=2),
            encoding="utf-8"
        )

    def search(self, query: str):
        memory = self.load()
        # VERY SIMPLE MATCHING FOR NOW
        return [
            m for m in memory
            if query.lower() in m["query"].lower()
        ]