"""Build the React app and copy it into backend/static before `fastapi deploy`."""

import shutil
import subprocess
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
FRONTEND = BACKEND.parent / "frontend"

npm = shutil.which("npm")
if npm is None:
    raise SystemExit("npm not found. Install Node.js first.")
subprocess.run([npm, "run", "build"], cwd=FRONTEND, check=True)
shutil.rmtree(BACKEND / "static", ignore_errors=True)
shutil.copytree(FRONTEND / "dist", BACKEND / "static")
print("Frontend copied to", BACKEND / "static")
