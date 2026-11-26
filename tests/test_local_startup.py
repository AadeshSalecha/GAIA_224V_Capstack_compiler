"""Exercise the default shell entry point without Docker or a listening server."""
import gzip
import os
from pathlib import Path
import shutil
import subprocess
import textwrap

import pytest


@pytest.fixture
def startup(tmp_path):
    root = Path(__file__).resolve().parents[1]
    (tmp_path/"scripts").mkdir()
    shutil.copyfile(root/"scripts/run.sh",tmp_path/"scripts/run.sh")
    (tmp_path/"data/db").mkdir(parents=True)
    (tmp_path/"data/db/gaia224v.sql.gz").write_bytes(gzip.compress(b"-- synthetic local dump\n"))
    commands = tmp_path/"commands"
    commands.mkdir()
    (commands/"docker").write_text(textwrap.dedent("""\
        #!/bin/sh
        case "$*" in
          info|"compose up -d"|"exec gaia224v-db pg_isready "*) exit 0 ;;
          "exec gaia224v-db psql "*)
            if [ "${STUB_HAS_SCHEMA:-0}" = 1 ]; then echo 1; fi
            exit 0 ;;
          "exec -i gaia224v-db psql "*)
            cat >/dev/null
            echo restore >> "$STUB_LOG"
            exit 0 ;;
          *) echo "Unexpected Docker invocation" >&2; exit 33 ;;
        esac
        """))
    (commands/"lsof").write_text("#!/bin/sh\nexit 1\n")
    (tmp_path/".venv/bin").mkdir(parents=True)
    (tmp_path/".venv/bin/python").write_text(textwrap.dedent("""\
        #!/bin/sh
        case "$*" in
          scripts/upgrade_local.py)
            echo upgrade >> "$STUB_LOG"
            if [ "${STUB_UPGRADE_FAIL:-0}" = 1 ]; then exit 7; fi ;;
          "-m uvicorn capstack.app:app --port 8000") echo uvicorn >> "$STUB_LOG" ;;
          *) echo "Unexpected Python invocation" >&2; exit 34 ;;
        esac
        """))
    for executable in [commands/"docker",commands/"lsof",tmp_path/".venv/bin/python"]:
        executable.chmod(0o755)
    log = tmp_path/"startup.log"

    def run(**overrides):
        env = {**os.environ,"PATH":str(commands)+os.pathsep+os.environ["PATH"],"STUB_LOG":str(log),**overrides}
        result = subprocess.run(["bash",str(tmp_path/"scripts/run.sh")],env=env,capture_output=True,text=True,timeout=10)
        return result,log.read_text().splitlines() if log.exists() else []
    return tmp_path,run


def test_first_start_without_listener_executes_the_app(startup):
    _,run = startup
    result,events = run()
    assert result.returncode == 0,result.stderr
    assert events == ["restore","upgrade","uvicorn"]


def test_existing_database_is_upgraded_before_the_app(startup):
    _,run = startup
    result,events = run(STUB_HAS_SCHEMA="1")
    assert result.returncode == 0,result.stderr
    assert events == ["upgrade","uvicorn"]


def test_broken_dump_stops_before_upgrade_and_server(startup):
    path,run = startup
    (path/"data/db/gaia224v.sql.gz").write_bytes(b"not a gzip stream")
    result,events = run()
    assert result.returncode != 0
    assert "upgrade" not in events and "uvicorn" not in events


def test_upgrade_failure_stops_the_server(startup):
    _,run = startup
    result,events = run(STUB_UPGRADE_FAIL="1")
    assert result.returncode == 7
    assert events == ["restore","upgrade"]
