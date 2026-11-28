"""Inicia a demonstração local pelo botão Run do PyCharm."""
import os
from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    project = Path(__file__).resolve().parent / "plataforma"
    env = os.environ.copy()
    env.setdefault("DJANGO_DEBUG", "1")
    env.setdefault("DJANGO_DEV_SITE", "fiodesol")
    sys.exit(subprocess.call(
        [sys.executable, "manage.py", "runserver", "127.0.0.1:8000"],
        cwd=project,
        env=env,
    ))
