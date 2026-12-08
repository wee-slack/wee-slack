from __future__ import annotations

from typing import List, Optional

import pytest

from slack.slack_conversation import SlackConversation
from slack.slack_message import SlackMessage
from tests.conftest import user_test2_id


def get_tags(
    conversation: SlackConversation, backlog: bool, log: Optional[bool]
) -> List[str]:
    message = SlackMessage(
        conversation,
        {"type": "message", "user": user_test2_id, "text": "hello", "ts": "1.0"},  # pyright: ignore [reportArgumentType]
    )
    coroutine = message.tags("conversation", backlog, log)
    with pytest.raises(StopIteration) as excinfo:
        coroutine.send(None)
    return excinfo.value.value.split(",")


def test_tags_logs_new_message(channel_public: SlackConversation):
    tags = get_tags(channel_public, backlog=False, log=None)
    assert "log1" in tags
    assert "no_log" not in tags


def test_tags_no_log_before_log_level(channel_public: SlackConversation):
    # The logger uses the first of the no_log and log level tags
    tags = get_tags(channel_public, backlog=False, log=False)
    assert tags.index("no_log") < tags.index("log1")


def test_tags_backlog_not_logged(channel_public: SlackConversation):
    tags = get_tags(channel_public, backlog=True, log=None)
    assert "no_log" in tags
    assert "log1" not in tags
    assert "notify_none" in tags


def test_tags_backlog_logged(channel_public: SlackConversation):
    tags = get_tags(channel_public, backlog=True, log=True)
    assert "log1" in tags
    assert "no_log" not in tags
    assert "notify_none" in tags
