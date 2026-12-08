from __future__ import annotations

import pytest

from slack.slack_conversation import latest_ts_from_info


@pytest.mark.parametrize(
    "info,ts",
    [
        ({"latest": "1700000000.000100"}, "1700000000.000100"),
        ({"latest": {"ts": "1700000000.000200", "text": "hi"}}, "1700000000.000200"),
        ({"latest": None}, "0.0"),
        ({}, "0.0"),
    ],
)
def test_latest_ts_from_info(info: dict[str, object], ts: str):
    assert latest_ts_from_info(info) == ts
