from __future__ import annotations

import pytest

from slack.shared import shared
from slack.slack_conversation import SlackConversation
from slack.slack_message import SlackMessage
from tests.conftest import user_test2_id


def render(conversation: SlackConversation, text: str) -> str:
    message = SlackMessage(
        conversation,
        {"type": "message", "user": user_test2_id, "text": text, "ts": "1.0"},  # pyright: ignore [reportArgumentType]
    )
    coroutine = message.render_message("conversation")
    with pytest.raises(StopIteration) as excinfo:
        coroutine.send(None)
    return excinfo.value.value


@pytest.mark.parametrize(
    "prefix,text,rendered",
    [
        ("", "one\ntwo", "one\ntwo"),
        ("· ", "one", "one"),
        ("· ", "one\ntwo\nthree", "one\n· two\n· three"),
        ("· ", "one\n\nthree", "one\n· \n· three"),
    ],
)
def test_multiline_prefix(
    channel_public: SlackConversation, prefix: str, text: str, rendered: str
):
    shared.config.look.multiline_prefix.value = prefix
    try:
        assert render(channel_public, text) == rendered
    finally:
        shared.config.look.multiline_prefix.value = ""
