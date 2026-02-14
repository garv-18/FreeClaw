import os

class MemoryManager:
    """
    Manages the SOUL.md file, mimicking OpenClaw's memory pattern.
    """
    def __init__(self, file_path: str = "/app/SOUL.md"):
        self.file_path = file_path

    def read_soul(self) -> str:
        if os.path.exists(self.file_path):
            with open(self.file_path, "r") as f:
                return f.read()
        return "No memory found."

    def write_soul(self, content: str):
        with open(self.file_path, "w") as f:
            f.write(content)

    def append_observation(self, observation: str):
        current_soul = self.read_soul()
        new_soul = f"{current_soul}\n\n## New Observation\n- {observation}"
        self.write_soul(new_soul)
