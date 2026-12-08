from __future__ import annotations

import json
from typing import Optional

import pytest

from slack.shared import shared
from slack.slack_conversation import SlackConversation
from slack.slack_message import MessagePriority, SlackMessage
from slack.slack_workspace import SlackWorkspace
from tests.conftest import channel_public_id, user_test1_id, user_test2_id


def set_prefs(
    workspace: SlackWorkspace,
    global_desktop: str,
    channel_desktop: Optional[str] = None,
    muted: bool = False,
):
    channels = (
        {
            channel_public_id: {
                "desktop": channel_desktop,
                "mobile": "default",
                "muted": muted,
                "suppress_at_channel": False,
            }
        }
        if channel_desktop
        else {"C0OTHER": {"desktop": "nothing", "mobile": "default", "muted": False}}
    )
    workspace._set_all_notification_prefs(  # pyright: ignore [reportPrivateUsage]
        json.dumps(
            {
                "channels": channels,
                "global": {
                    "global_desktop": global_desktop,
                    "global_mpdm_desktop": "everything",
                    "global_keywords": "keyword",
                },
            }
        )
    )


def message(channel: SlackConversation, text: str) -> SlackMessage:
    return SlackMessage(
        channel,
        {"type": "message", "user": user_test2_id, "text": text, "ts": "1.0"},  # pyright: ignore [reportArgumentType]
    )


@pytest.mark.parametrize(
    "global_desktop,channel_desktop,level",
    [
        ("mentions_dms", None, "mentions_dms"),
        ("everything", None, "everything"),
        ("everything", "default", "everything"),
        ("everything", "nothing", "nothing"),
        ("nothing", "mentions_dms", "mentions_dms"),
        ("mentions_dms", "everything", "everything"),
    ],
)
def test_notify_level(
    workspace: SlackWorkspace,
    channel_public: SlackConversation,
    global_desktop: str,
    channel_desktop: Optional[str],
    level: str,
):
    set_prefs(workspace, global_desktop, channel_desktop)
    assert channel_public.notify_level == level


@pytest.mark.parametrize(
    "enabled,level,text,priority",
    [
        (False, "everything", "hello", MessagePriority.MESSAGE),
        (False, "nothing", f"<@{user_test1_id}>", MessagePriority.HIGHLIGHT),
        (True, "everything", "hello", MessagePriority.PRIVATE),
        (True, "everything", f"<@{user_test1_id}>", MessagePriority.HIGHLIGHT),
        (True, "mentions_dms", "hello", MessagePriority.MESSAGE),
        (True, "mentions_dms", f"<@{user_test1_id}>", MessagePriority.HIGHLIGHT),
        (True, "mentions_dms", "a keyword", MessagePriority.HIGHLIGHT),
        (True, "nothing", "hello", MessagePriority.MESSAGE),
        (True, "nothing", f"<@{user_test1_id}>", MessagePriority.MESSAGE),
    ],
)
def test_priority(
    workspace: SlackWorkspace,
    channel_public: SlackConversation,
    enabled: bool,
    level: str,
    text: str,
    priority: MessagePriority,
):
    shared.config.look.slack_notify_levels.value = enabled
    set_prefs(workspace, "mentions_dms", level)
    assert message(channel_public, text).priority("conversation") == priority


def test_priority_thread_ignores_level(
    workspace: SlackWorkspace, channel_public: SlackConversation
):
    shared.config.look.slack_notify_levels.value = True
    set_prefs(workspace, "mentions_dms", "nothing")
    msg = message(channel_public, f"<@{user_test1_id}>")
    assert msg.priority("thread") == MessagePriority.HIGHLIGHT


def test_priority_muted_takes_precedence(
    workspace: SlackWorkspace, channel_public: SlackConversation
):
    shared.config.look.slack_notify_levels.value = True
    set_prefs(workspace, "mentions_dms", "everything", muted=True)
    assert message(channel_public, "hello").priority("conversation") == (
        MessagePriority.NONE
    )


def test_priority_muted_all_ignores_level(
    workspace: SlackWorkspace, channel_public: SlackConversation
):
    shared.config.look.slack_notify_levels.value = True
    shared.config.look.muted_conversations_notify.value = "all"
    try:
        set_prefs(workspace, "mentions_dms", "everything", muted=True)
        assert message(channel_public, "hello").priority("conversation") == (
            MessagePriority.MESSAGE
        )
    finally:
        shared.config.look.muted_conversations_notify.value = "personal_highlights"
