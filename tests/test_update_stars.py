#!/usr/bin/env python3
"""Tests for update_stars.py."""

import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Ensure the scripts directory is on the path so we can import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from update_stars import (
    format_stars,
    parse_existing_stars,
    build_badge,
    BADGE_RE,
    fetch_stars,
    fetch_stars_with_retry,
)


class TestFormatStars(unittest.TestCase):
    def test_format_stars_less_than_1000(self):
        self.assertEqual(format_stars(500), "500")
        self.assertEqual(format_stars(0), "0")
        self.assertEqual(format_stars(999), "999")

    def test_format_stars_thousands(self):
        self.assertEqual(format_stars(1000), "1k")
        self.assertEqual(format_stars(1500), "1.5k")
        self.assertEqual(format_stars(12345), "12.3k")
        self.assertEqual(format_stars(100000), "100k")

    def test_format_stars_millions(self):
        self.assertEqual(format_stars(1000000), "1M")
        self.assertEqual(format_stars(2500000), "2.5M")
        self.assertEqual(format_stars(1234567), "1.2M")


class TestParseExistingStarts(unittest.TestCase):
    def test_parse_existing_stars(self):
        badge = "<!--stars:repo-->⭐&nbsp;87.2k<!--/stars-->"
        # Should extract from the badge text (after removing HTML comments)
        # The function takes the inner badge text, so we pass the group
        inner = "⭐&nbsp;87.2k"
        self.assertEqual(parse_existing_stars(inner), "87.2k")

    def test_parse_existing_stars_with_extra_text(self):
        inner = "⭐&nbsp;1.5k and something"
        self.assertEqual(parse_existing_stars(inner), "1.5k")

    def test_parse_existing_stars_no_match(self):
        inner = "No star here"
        self.assertIsNone(parse_existing_stars(inner))


class TestBuildBadge(unittest.TestCase):
    def test_build_badge(self):
        result = build_badge("owner/repo", "12.3k")
        expected = "<!--stars:owner/repo-->⭐&nbsp;12.3k<!--/stars-->"
        self.assertEqual(result, expected)

    def test_build_badge_zero(self):
        result = build_badge("owner/repo", "0")
        expected = "<!--stars:owner/repo-->⭐&nbsp;0<!--/stars-->"
        self.assertEqual(result, expected)


class TestBadgeRegex(unittest.TestCase):
    def test_regex_matches_full_badge(self):
        text = "<!--stars:owner/repo-->⭐&nbsp;1k<!--/stars-->"
        match = BADGE_RE.search(text)
        self.assertIsNotNone(match)
        self.assertEqual(match.group("repo"), "owner/repo")
        self.assertEqual(match.group("badge"), "⭐&nbsp;1k")

    def test_regex_ignores_code_blocks(self):
        # The regex uses negative lookbehind for backtick before the opening comment
        text = "`<!--stars:owner/repo-->⭐&nbsp;1k<!--/stars-->`"
        match = BADGE_RE.search(text)
        self.assertIsNone(match)


class TestFetchStars(unittest.TestCase):
    @patch("update_stars.requests.get")
    def test_successful_fetch(self, mock_get):
        mock_response = MagicMock()
        mock_response.ok = True
        mock_response.status_code = 200
        mock_response.json.return_value = {"stargazers_count": 1234}
        mock_get.return_value = mock_response

        stars, status = fetch_stars("owner/repo", None)
        self.assertEqual(stars, 1234)
        self.assertEqual(status, 200)

    @patch("update_stars.requests.get")
    def test_not_found(self, mock_get):
        mock_response = MagicMock()
        mock_response.ok = False
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        stars, status = fetch_stars("owner/repo", None)
        self.assertEqual(stars, 0)
        self.assertEqual(status, 404)

    @patch("update_stars.requests.get")
    def test_network_error(self, mock_get):
        mock_get.side_effect = Exception("Network error")
        stars, status = fetch_stars("owner/repo", None)
        self.assertEqual(stars, 0)
        self.assertEqual(status, -1)


class TestFetchStarsWithRetry(unittest.TestCase):
    @patch("update_stars.fetch_stars")
    def test_success_first_try(self, mock_fetch):
        mock_fetch.return_value = (500, 200)
        result = fetch_stars_with_retry("owner/repo", None)
        self.assertEqual(result, 500)
        mock_fetch.assert_called_once_with("owner/repo", None)

    @patch("update_stars.fetch_stars")
    def test_fail_then_retry_success(self, mock_fetch):
        # First call returns 403, second returns 200
        mock_fetch.side_effect = [(0, 403), (500, 200)]
        result = fetch_stars_with_retry("owner/repo", None)
        self.assertEqual(result, 500)
        self.assertEqual(mock_fetch.call_count, 2)

    @patch("update_stars.fetch_stars")
    def test_all_attempts_fail(self, mock_fetch):
        mock_fetch.return_value = (0, 500)  # server error, retry
        result = fetch_stars_with_retry("owner/repo", None)
        self.assertIsNone(result)
        # Should have retried MAX_RETRIES (3) times
        self.assertEqual(mock_fetch.call_count, 3)

    @patch("update_stars.fetch_stars")
    def test_no_retry_on_client_error(self, mock_fetch):
        mock_fetch.return_value = (0, 401)
        result = fetch_stars_with_retry("owner/repo", None)
        self.assertIsNone(result)
        mock_fetch.assert_called_once()


if __name__ == "__main__":
    unittest.main()
