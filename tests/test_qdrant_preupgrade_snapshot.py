"""Run the pre-upgrade snapshot tasks against a stand-in Qdrant API."""

import json
import subprocess
import sys
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread

import pytest
import yaml

TASKS = Path(__file__).resolve().parent.parent / "roles/qdrant_docker/tasks"
KEY = "fixture-admin-key"
SNAPSHOT = {"name": "full", "size": 10, "checksum": "abc"}


class Api(HTTPServer):
    created = False
    listed: list = []


@pytest.fixture
def api() -> Iterator[Api]:
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            server.created = True
            self.answer(SNAPSHOT)

        def do_GET(self) -> None:
            self.answer(server.listed)

        def answer(self, result: object) -> None:
            self.send_response(200 if self.headers["api-key"] == KEY else 401)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"result": result}).encode())

    server = Api(("127.0.0.1", 0), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


@pytest.mark.parametrize(
    ("running", "settings", "listed", "created", "message"),
    [
        ("id", {}, [SNAPSHOT], True, "Created and verified Qdrant pre-upgrade snapshot"),
        ("id", {}, [], True, "missing from the full-storage snapshot list"),
        ("id", {"free_space_factor": 1e18}, [SNAPSHOT], False, "Insufficient free space"),
        ("", {"when_stopped": "skip"}, [SNAPSHOT], False, "proceeding with deployment"),
        ("", {"when_stopped": "fail"}, [SNAPSHOT], False, "refusing deployment"),
    ],
)
def test_an_image_upgrade_needs_a_verified_snapshot(
    tmp_path: Path, api: Api, running: str, settings: dict, listed: list, created: bool, message: str
) -> None:
    api.listed = listed
    playbook = tmp_path / "play.yml"
    playbook.write_text(
        json.dumps(
            [
                {
                    "hosts": "localhost",
                    "connection": "local",
                    "gather_facts": False,
                    "vars_files": [str(TASKS.parent / "defaults/main.yml")],
                    "vars": {"ansible_python_interpreter": sys.executable},
                    "tasks": [{"ansible.builtin.include_tasks": str(TASKS / "preupgrade-snapshot.yml")}],
                }
            ]
        )
    )
    variables = {
        "qdrant_docker_api_key": KEY,
        "qdrant_docker_http_port": api.server_port,
        "qdrant_docker_image": "new",
        "qdrant_docker_running_check": {"stdout": running},
        "qdrant_docker_running_image": {"stdout": "old"},
        "qdrant_docker_snapshots_dir": str(tmp_path),
        "qdrant_docker_storage_dir": str(tmp_path),
        **{f"qdrant_docker_preupgrade_snapshot_{name}": value for name, value in settings.items()},
    }
    (tmp_path / "vars.json").write_text(json.dumps(variables))

    result = subprocess.run(
        ["ansible-playbook", "-vvv", "-i", "localhost,", "-e", f"@{tmp_path / 'vars.json'}", str(playbook)],
        capture_output=True,
        text=True,
        check=False,
    )

    output = " ".join(result.stdout.split())
    assert message in output, result.stdout + result.stderr
    assert (result.returncode == 0) is message.startswith(("Created", "proceeding"))
    assert api.created is created
    assert KEY not in result.stdout


def test_the_snapshot_precedes_the_deployment() -> None:
    tasks = yaml.safe_load((TASKS / "main.yml").read_text())
    steps = [task.get("ansible.builtin.include_tasks") or task.get("name") for task in tasks]
    assert steps.index("preupgrade-snapshot.yml") < steps.index("Deploy qdrant via docker compose")


def test_role_readme_documents_full_storage_restore_and_root_links_it() -> None:
    role_readme = (TASKS.parent / "README.md").read_text()
    root_readme = (TASKS.parents[2] / "README.md").read_text()
    assert "## Restoring a pre-upgrade snapshot" in role_readme
    assert "GET /snapshots" in role_readme
    assert "--storage-snapshot <path>" in role_readme
    assert "snapshot recover API" in role_readme
    assert "[`qdrant_docker`](roles/qdrant_docker/README.md)" in root_readme


def test_every_task_with_the_admin_key_hides_its_output() -> None:
    for task in yaml.safe_load((TASKS / "preupgrade-snapshot.yml").read_text()):
        if "qdrant_docker_api_key" in yaml.safe_dump(task):
            assert task.get("no_log") is True, task["name"]
        assert task.get("ignore_errors") is not True, task["name"]
