import unittest
from extractors import extract_markdown_link, extract_title


class TestMarkdownExtractor(unittest.TestCase):
    def test_extract_markdown_links(self):
        matches = extract_markdown_link(
            "This is text with an [link](http://testlink.com)"
        )
        self.assertEqual(matches, [("link", "http://testlink.com")])

    def test_extract_markdown_images(self):
        matches = extract_markdown_link(
            (
                "This is text with an ![hero image](http://testlink.gif)"
                "and some ![random test image 2](https://testlink2.jpeg)"
            ),
            True,
        )
        self.assertEqual(
            matches,
            [
                ("hero image", "http://testlink.gif"),
                ("random test image 2", "https://testlink2.jpeg"),
            ],
        )

    def test_extract_markdown_links_multiple(self):
        text = (
            "Link to [docs](https://example.com/docs) and "
            "another [resource](http://example.org/resource)."
        )
        matches = extract_markdown_link(text)
        self.assertEqual(
            matches,
            [
                ("docs", "https://example.com/docs"),
                ("resource", "http://example.org/resource"),
            ],
        )

    def test_extract_markdown_links_with_no_matches(self):
        matches = extract_markdown_link("Plain text without markup")
        self.assertEqual(matches, [])

    def test_extract_markdown_links_ignore_images(self):
        text = "![logo](https://example.com/logo.png) and [link](https://example.com)"
        matches = extract_markdown_link(text)
        self.assertEqual(matches, [("link", "https://example.com")])

    def test_extract_markdown_images_ignore_links(self):
        text = "Check [docs](https://example.com/docs) and ![badge](https://example.com/badge.svg)"
        matches = extract_markdown_link(text, True)
        self.assertEqual(matches, [("badge", "https://example.com/badge.svg")])

    def test_extract_title(self):
        text = "# Hello"
        self.assertEqual("Hello", extract_title(text))

    def test_extract_title_raises_error(self):
        text = "Hello"
        with self.assertRaises(ValueError):
            extract_title(text)

        with self.assertRaises(TypeError):
            extract_title(None)
