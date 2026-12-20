import json
import subprocess
import sys
from pathlib import Path

from echoes_cli.app import main


def test_cli_list_json_fresh_state(tmp_path, capsys):
    missing_save = tmp_path / "does-not-exist.json"
    exit_code = main(["--save", str(missing_save), "list", "--json"])
    assert exit_code == 0
    assert not missing_save.exists()

    captured = capsys.readouterr()
    assert captured.err == ""
    data = json.loads(captured.out)

    assert set(data.keys()) == {"echoes", "summary"}
    assert isinstance(data["echoes"], list)
    assert len(data["echoes"]) > 0
    for item in data["echoes"]:
        assert set(item.keys()) == {"id", "day_index", "title", "district", "status"}
        assert isinstance(item["id"], str)
        assert isinstance(item["day_index"], int)
        assert isinstance(item["title"], str)
        assert isinstance(item["district"], str)
        assert isinstance(item["status"], str)

    assert set(data["summary"].keys()) == {"tokens", "completed", "ending"}
    assert data["summary"]["tokens"] == 0
    assert data["summary"]["completed"] == 0
    assert isinstance(data["summary"]["ending"], str)


def test_play_py_list_json_stdout_only(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    missing_save = tmp_path / "fresh.json"
    proc = subprocess.run(
        [sys.executable, "play.py", "--save", str(missing_save), "list", "--json"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=True,
    )
    assert proc.stderr == ""
    data = json.loads(proc.stdout)
    assert "echoes" in data
    assert "summary" in data
    assert len(data["echoes"]) > 0
