"""Run the role's container checks against a stand-in docker command."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

TASKS = Path(__file__).resolve().parent.parent / "roles/qdrant_docker/tasks/main.yml"
NAMES = (
    "Check if qdrant container is running",
    "Inspect the qdrant container image",
    "Clean stale qdrant Docker state before fresh deployment",
)


@pytest.mark.parametrize(("ps_exit_code", "cleaned"), [(0, True), (1, False)])
def test_storage_is_cleaned_only_after_docker_answered(tmp_path: Path, ps_exit_code: int, cleaned: bool) -> None:
    log = tmp_path / "calls"
    docker = tmp_path / "docker"
    docker.write_text(f'#!/bin/sh\necho "$1 $2" >> {log}\n[ "$1" = ps ] && exit {ps_exit_code}\nexit 1\n')
    docker.chmod(0o755)
    tasks = [task for task in yaml.safe_load(TASKS.read_text()) if task.get("name") in NAMES]
    assert len(tasks) == len(NAMES)
    playbook = tmp_path / "play.yml"
    playbook.write_text(
        json.dumps(
            [
                {
                    "hosts": "localhost",
                    "connection": "local",
                    "gather_facts": False,
                    "vars": {
                        "ansible_python_interpreter": sys.executable,
                        "qdrant_docker_container_name": "qdrant",
                        "qdrant_docker_data_dir": str(tmp_path),
                    },
                    "tasks": tasks,
                }
            ]
        )
    )

    result = subprocess.run(
        ["ansible-playbook", "-i", "localhost,", str(playbook)],
        env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"},
        capture_output=True,
        text=True,
        check=False,
    )

    assert (result.returncode == 0) is cleaned, result.stdout + result.stderr
    assert ("compose down" in log.read_text()) is cleaned
