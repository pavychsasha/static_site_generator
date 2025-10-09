import unittest

from textnode import TextNode, TextType


class TestTextNode(unittest.TestCase):
    def test_eq_same_attributes(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    def test_eq_detects_differences(self):
        base = TextNode("Sample", TextType.PLAIN)
        different_text = TextNode("Sample!", TextType.PLAIN)
        different_type = TextNode("Sample", TextType.BOLD)
        different_url = TextNode(
            "Sample", TextType.PLAIN, url="https://test.test")

        self.assertNotEqual(base, different_text)
        self.assertNotEqual(base, different_type)
        self.assertNotEqual(base, different_url)

    def test_eq_non_textnode(self):
        node = TextNode("Sample", TextType.BOLD)
        self.assertFalse(node == "Sample")

    def test_repr_and_attributes(self):
        italic = TextNode("Test", TextType.ITALIC)
        self.assertEqual(repr(italic), "TextNode(Test, italic, None)")
        self.assertEqual(italic.text, "Test")
        self.assertEqual(italic.text_type, TextType.ITALIC)
        self.assertIsNone(italic.url)

        link = TextNode("test.test", TextType.LINK, url="https://test.test")
        self.assertEqual(
            repr(link),
            "TextNode(test.test, link, https://test.test)",
        )
        self.assertEqual(link.url, "https://test.test")


if __name__ == "__main__":
    unittest.main()
