from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from slack import register
from slack.shared import shared


@pytest.fixture
def state_path(tmp_path: Path):
    path = tmp_path / "slack_last_logged.json"
    with patch.object(register, "last_logged_path", return_value=str(path)):
        yield path


@pytest.mark.parametrize("content", ["[]", '"x"', '{"a": 1}', "not json"])
@patch.object(register, "print_error")
def test_load_invalid_state(print_error: MagicMock, state_path: Path, content: str):
    state_path.write_text(content)
    register.load_last_logged()
    assert shared.last_logged == {}


def test_load_valid_state(state_path: Path):
    state_path.write_text(json.dumps({"T1.C1": "1.0"}))
    register.load_last_logged()
    assert shared.last_logged == {"T1.C1": "1.0"}


@patch.object(register, "print_error")
def test_save_error_is_reported_once(print_error: MagicMock, state_path: Path):
    state_path.parent.chmod(0o500)
    try:
        shared.last_logged = {"T1.C1": "1.0"}
        shared.last_logged_changed = True
        register.save_last_logged()
        register.save_last_logged()
        assert print_error.call_count == 1
    finally:
        state_path.parent.chmod(0o700)
