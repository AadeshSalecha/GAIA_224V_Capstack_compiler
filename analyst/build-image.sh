#!/bin/bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD_CONTEXT="$(mktemp -d -t gaia-analyst-build-XXXXXXXX)"
trap 'rm -rf "$BUILD_CONTEXT"' EXIT
# Explicitly stage code only. Never traverse pgdata, .venv or private source data.
python3 - "$REPO_ROOT" "$BUILD_CONTEXT" <<'PY'
from pathlib import Path
import shutil
import sys
source, target = map(Path, sys.argv[1:])
files = list((source / 'analyst').glob('*.py')) + list((source / 'capstack').rglob('*.py'))
files += [source / 'analyst' / name for name in ['Dockerfile', 'Dockerfile.dockerignore', 'requirements.txt', 'vocabulary.json', 'start.sh']]
files += [source / 'db' / 'schema.sql']
for path in files:
    destination = target / path.relative_to(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)
PY
docker build -f "$BUILD_CONTEXT/analyst/Dockerfile" "$@" "$BUILD_CONTEXT"
