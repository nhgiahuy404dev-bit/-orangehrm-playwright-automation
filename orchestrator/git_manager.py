import subprocess
from pathlib import Path


class GitManager:
    def __init__(self, root: Path):
        self.root = root

    def status(self) -> str:
        result = subprocess.run(
            ["git", "status", "--short", "--branch"],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            detail = (result.stderr or result.stdout).strip()
            return f"Không phải Git repository hoặc Git không thể truy cập: {detail}"
        return result.stdout.strip()

    def is_repository(self) -> bool:
        result = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return result.returncode == 0
