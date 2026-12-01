from __future__ import annotations

import pytest

from slack.slack_conversation import SlackConversation
from tests.conftest import user_test1_id


def linkify(conversation: SlackConversation, text: str, markdown: bool) -> str:
    coroutine = conversation.linkify_text(text, markdown)
    with pytest.raises(StopIteration) as excinfo:
        coroutine.send(None)
    return excinfo.value.value


def nick(conversation: SlackConversation) -> str:
    return conversation.workspace.users[user_test1_id].result().nick.raw_nick


def test_mrkdwn_escapes_text_and_keeps_links(channel_public: SlackConversation):
    text = f"a < b & c @{nick(channel_public)} <https://example.com/?a=1&b=2|label>"
    assert linkify(channel_public, text, markdown=False) == (
        f"a &lt; b &amp; c <@{user_test1_id}> <https://example.com/?a=1&amp;b=2|label>"
    )


def test_markdown_only_replaces_mentions(channel_public: SlackConversation):
    text = f"a < b & c @{nick(channel_public)} **bold** [label](https://example.com/?a=1&b=2)"
    assert linkify(channel_public, text, markdown=True) == (
        f"a < b & c <@{user_test1_id}> **bold** [label](https://example.com/?a=1&b=2)"
    )


def test_weechat_formatting_chars(channel_public: SlackConversation):
    text = "\x02bold\x02 \x1ditalic\x1d"
    assert linkify(channel_public, text, markdown=False) == "*bold* _italic_"
    assert linkify(channel_public, text, markdown=True) == "**bold** _italic_"
