from __future__ import annotations

from slack.slack_message_buffer import split_slack_links


def test_no_links():
    assert split_slack_links("a < b > c <3 <not a link|label>") == [
        "a < b > c <3 <not a link|label>"
    ]


def test_link_with_label_and_text_around():
    assert split_slack_links("see the <https://example.com/a?b=c&d=e|event page>.") == [
        "see the ",
        ("https://example.com/a?b=c&d=e", "event page"),
        ".",
    ]


def test_link_without_label():
    assert split_slack_links("<https://example.com>") == [("https://example.com", None)]


def test_multiple_links_and_mailto():
    assert split_slack_links("<http://example.com|one><mailto:a@example.com|two>") == [
        ("http://example.com", "one"),
        ("mailto:a@example.com", "two"),
    ]
