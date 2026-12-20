from typing import Optional
from unittest.mock import AsyncMock

from slack.shared import shared
from slack.slack_conversation import SlackConversation
from slack.slack_message import SlackTs


def close_buffer(
    channel: SlackConversation,
    current_buffer: str,
    last_printed_ts: Optional[SlackTs] = SlackTs("1700000000.000200"),
):
    channel._buffer_pointer = "0x1"  # pyright: ignore [reportPrivateUsage]
    channel._is_joined = True  # pyright: ignore [reportPrivateUsage]
    channel.last_printed_ts = last_printed_ts
    shared.current_buffer_pointer = current_buffer
    channel._should_update_server_on_buffer_close = False  # pyright: ignore [reportPrivateUsage]
    mark = AsyncMock()
    channel.api.conversations_mark = mark
    channel._buffer_close_cb("", "0x1")  # pyright: ignore [reportPrivateUsage]
    return mark


def test_close_current_buffer_marks_read(channel_public: SlackConversation):
    mark = close_buffer(channel_public, current_buffer="0x1")
    mark.assert_awaited_once_with(channel_public, SlackTs("1700000000.000200"))


def test_close_other_buffer_keeps_read_marker(channel_public: SlackConversation):
    channel_public.last_read_line_ts = lambda: None
    mark = close_buffer(channel_public, current_buffer="0x2")
    mark.assert_not_awaited()


def test_close_current_empty_buffer_does_not_mark(channel_public: SlackConversation):
    channel_public.last_read_line_ts = lambda: None
    mark = close_buffer(channel_public, current_buffer="0x1", last_printed_ts=None)
    mark.assert_not_awaited()
