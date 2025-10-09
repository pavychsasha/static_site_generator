import enum
import unittest
from textnode import BlockType, TextNode, TextType
from converter import (
    text_node_to_html_node,
    split_nodes_delimeter,
    split_nodes_link,
    text_to_textnodes,
    markdown_to_blocks,
    block_to_block_type,
    markdown_to_html_node,
)


class TestTextNodeToHtmlConverter(unittest.TestCase):
    def test_plain_text(self):
        node = TextNode("This is a text node", TextType.PLAIN)
        html_node = text_node_to_html_node(node)
        self.assertIsNone(html_node.tag)
        self.assertEqual(html_node.value, "This is a text node")

    def test_bold_text(self):
        node = TextNode("bold", TextType.BOLD)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "b")
        self.assertEqual(html_node.value, "bold")

    def test_italic_text(self):
        node = TextNode("italic", TextType.ITALIC)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "i")

    def test_code_text(self):
        node = TextNode("print('hi')", TextType.CODE)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "code")
        self.assertEqual(html_node.value, "print('hi')")

    def test_link_text(self):
        node = TextNode("test.test", TextType.LINK, url="https://test.test")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.value, "test.test")
        self.assertEqual(html_node.props, {"href": "https://test.test"})

    def test_image_text(self):
        node = TextNode("Boot logo", TextType.IMAGE, url="https://test.test/logo.png")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "img")
        self.assertEqual(html_node.value, "")
        self.assertEqual(
            html_node.props,
            {
                "src": "https://test.test/logo.png",
                "alt": "Boot logo",
            },
        )

    def test_unknown_type_raises(self):
        class FakeType(enum.Enum):
            UNKNOWN = 0

        node = TextNode("text", FakeType.UNKNOWN)
        with self.assertRaises(ValueError):
            text_node_to_html_node(node)


class TestSplitNodesDelitmeter(unittest.TestCase):
    def test_split_nodes_returns_expected_base_case(self):
        node = TextNode("This is text with a `code block` word", TextType.PLAIN)
        new_nodes = split_nodes_delimeter([node], "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.PLAIN, None),
                TextNode("code block", TextType.CODE, None),
                TextNode(" word", TextType.PLAIN, None),
            ],
        )

    def test_split_nodes_returns_expected_with_multiple_nested_items(self):
        node = TextNode(
            "This is _first italic block_ multiple code block _second code block_",
            TextType.PLAIN,
        )
        new_nodes = split_nodes_delimeter([node], "_", TextType.ITALIC)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is ", TextType.PLAIN, None),
                TextNode("first italic block", TextType.ITALIC, None),
                TextNode(" multiple code block ", TextType.PLAIN, None),
                TextNode("second code block", TextType.ITALIC, None),
            ],
        )

    def test_split_nodes_keeps_non_plain_nodes_unchanged(self):
        bold_node = TextNode("Bold text", TextType.BOLD)
        result = split_nodes_delimeter([bold_node], "`", TextType.CODE)
        self.assertEqual(result, [bold_node])

    def test_split_nodes_passes_text_node_without_delimeter(self):
        plain_node = TextNode("No delimiter present", TextType.PLAIN)
        res = split_nodes_delimeter([plain_node], "`", TextType.CODE)
        self.assertEqual(res, [plain_node])

    def test_split_nodes_raises_when_missing_closing_delimeter(self):
        plain_node = TextNode("`missing closing", TextType.PLAIN)
        with self.assertRaises(ValueError):
            split_nodes_delimeter([plain_node], "`", TextType.CODE)

    def test_split_nodes_handles_multiple_plain_nodes(self):
        nodes = [
            TextNode("First `code` block", TextType.PLAIN),
            TextNode("Second `snippet` block", TextType.PLAIN),
        ]
        result = split_nodes_delimeter(nodes, "`", TextType.CODE)
        self.assertEqual(
            result,
            [
                TextNode("First ", TextType.PLAIN, None),
                TextNode("code", TextType.CODE, None),
                TextNode(" block", TextType.PLAIN, None),
                TextNode("Second ", TextType.PLAIN, None),
                TextNode("snippet", TextType.CODE, None),
                TextNode(" block", TextType.PLAIN, None),
            ],
        )

    def test_delim_multiple_types(self):
        node = TextNode("**bold** and _italic_", TextType.PLAIN)
        new_nodes = split_nodes_delimeter([node], "**", TextType.BOLD)
        new_nodes = split_nodes_delimeter(new_nodes, "_", TextType.ITALIC)
        self.assertListEqual(
            [
                TextNode("bold", TextType.BOLD),
                TextNode(" and ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
            ],
            new_nodes,
        )


class TestSplitNodesLink(unittest.TestCase):
    def test_split_links(self):
        node = TextNode(
            "This is text with an [link](https://test.com) and another [second link](https://test2.com)",
            TextType.PLAIN,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "https://test.com"),
                TextNode(" and another ", TextType.PLAIN),
                TextNode("second link", TextType.LINK, "https://test2.com"),
            ],
            new_nodes,
        )

    def test_split_multiple_nodes_link(self):
        node_1 = TextNode(
            "This is text with an [link](https://test.com)",
            TextType.PLAIN,
        )
        node_2 = TextNode(
            "Another [second link](https://test2.com)",
            TextType.PLAIN,
        )
        new_nodes = split_nodes_link([node_1, node_2])

        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "https://test.com"),
                TextNode("Another ", TextType.PLAIN),
                TextNode("second link", TextType.LINK, "https://test2.com"),
            ],
            new_nodes,
        )

    def test_split_links_preserves_surrounding_text(self):
        node = TextNode(
            "Intro [link](https://test.com) outro text",
            TextType.PLAIN,
        )

        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("Intro ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "https://test.com"),
                TextNode(" outro text", TextType.PLAIN),
            ],
            new_nodes,
        )

    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://test.gif) and another ![second image](https://test2.png)",
            TextType.PLAIN,
        )

        new_nodes = split_nodes_link([node], is_image=True)
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.PLAIN),
                TextNode("image", TextType.IMAGE, "https://test.gif"),
                TextNode(" and another ", TextType.PLAIN),
                TextNode("second image", TextType.IMAGE, "https://test2.png"),
            ],
            new_nodes,
        )

    def test_split_multiple_nodes_images(self):
        node_1 = TextNode(
            "This is text with an ![image](https://test.com/somelink.gif)",
            TextType.PLAIN,
        )
        node_2 = TextNode(
            "Another ![second image](https://test2.com/somelink2.jpeg)",
            TextType.PLAIN,
        )
        new_nodes = split_nodes_link([node_1, node_2], is_image=True)

        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.PLAIN),
                TextNode("image", TextType.IMAGE, "https://test.com/somelink.gif"),
                TextNode("Another ", TextType.PLAIN),
                TextNode(
                    "second image", TextType.IMAGE, "https://test2.com/somelink2.jpeg"
                ),
            ],
            new_nodes,
        )


class TestTextToTextnode(unittest.TestCase):
    def test_text_to_textnodes_parses_markdown_sequence(self):
        text = (
            "This is **text** with an _italic_"
            " word and a `code block` and an "
            "![obi wan image](https://test.com/testimage.jpeg) "
            "and a [link](https://test.test)"
        )

        result = text_to_textnodes(text)

        self.assertEqual(
            result,
            [
                TextNode("This is ", TextType.PLAIN),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.PLAIN),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.PLAIN),
                TextNode(
                    "obi wan image",
                    TextType.IMAGE,
                    "https://test.com/testimage.jpeg",
                ),
                TextNode(" and a ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "https://test.test"),
            ],
        )

    def test_text_to_textnodes_raises_for_unclosed_delimiter(self):
        with self.assertRaises(ValueError):
            text_to_textnodes("This text has **no closing delimiter")


class TestMarkdownBlocks(unittest.TestCase):
    def test_markdown_to_blocks_returns_expected_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
        """
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_markdown_to_blocks_ignores_empty_blocks(self):
        md = "First paragraph\n\n\n\nSecond paragraph"

        blocks = markdown_to_blocks(md)

        self.assertEqual(blocks, ["First paragraph", "Second paragraph"])


class TestBlockToBlockType(unittest.TestCase):
    def test_block_to_block_type_heading(self):
        block = "### Sample Heading"

        result = block_to_block_type(block)

        self.assertEqual(result, BlockType.HEADING)

    def test_block_to_block_type_heading_requires_space(self):
        block = "##Heading"

        result = block_to_block_type(block)

        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_block_to_block_type_heading_max_depth(self):
        block = "###### Level Six"

        result = block_to_block_type(block)

        self.assertEqual(result, BlockType.HEADING)

    def test_block_to_block_type_heading_too_many_hashes(self):
        block = "####### Too Many"

        result = block_to_block_type(block)

        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_block_to_block_type_code_block(self):
        block = "```\nprint('hi')\n```"

        result = block_to_block_type(block)

        self.assertEqual(result, BlockType.CODE)

    def test_block_to_block_type_quote_block(self):
        block = "> First line\n> Second line"

        result = block_to_block_type(block)

        self.assertEqual(result, BlockType.QUOTE)

    def test_block_to_block_type_unordered_list(self):
        block = "- item one\n- item two"

        result = block_to_block_type(block)

        self.assertEqual(result, BlockType.UNORDERED_LIST)

    def test_block_to_block_type_ordered_list(self):
        block = "1. first\n2. second\n3. third"

        result = block_to_block_type(block)

        self.assertEqual(result, BlockType.ORDERED_LIST)

    def test_block_to_block_type_ordered_list_invalid_sequence(self):
        block = "1. first\n3. second"

        result = block_to_block_type(block)

        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_block_to_block_type_defaults_to_paragraph(self):
        block = "Just a plain paragraph without special syntax"

        result = block_to_block_type(block)

        self.assertEqual(result, BlockType.PARAGRAPH)


class TestMardownToHtml(unittest.TestCase):
    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>"

        self.assertEqual(html, expected)

    def test_lists(self):
        md = """
- unordered 1
- unordered 2
- unordered 3

1. Ordered 1
2. Ordered 2
3. Ordered 3
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><ul><li>unordered 1</li><li>unordered 2</li><li>unordered 3</li></ul><ol><li>Ordered 1</li><li>Ordered 2</li><li>Ordered 3</li></ol></div>",
        )

    def test_heading_and_blockquote(self):
        md = """
# Heading Level 1

> Leading quote line
> continues with **bold** and _italic_
"""

        node = markdown_to_html_node(md)

        self.assertEqual(node.tag, "div")
        self.assertEqual(len(node.children), 2)
        self.assertEqual(node.children[0].tag, "h1")
        self.assertEqual(node.children[0].children[0].value, "# Heading Level 1")

        blockquote_html = node.children[1].to_html()
        self.assertEqual(
            blockquote_html,
            "<blockquote>Leading quote line continues with <b>bold</b> and <i>italic</i></blockquote>",
        )

    def test_mixed_blocks_structure(self):
        md = """
Paragraph with [link](https://example.com)

> Quoted text that spans
> multiple lines

- first item
- second item with _italic_
"""

        node = markdown_to_html_node(md)

        self.assertEqual(node.tag, "div")
        self.assertEqual(len(node.children), 3)
        self.assertEqual(
            [child.tag for child in node.children],
            ["p", "blockquote", "ul"],
        )

        paragraph_children = node.children[0].children
        self.assertEqual(len(paragraph_children), 2)
        self.assertEqual(paragraph_children[1].tag, "a")
        self.assertEqual(paragraph_children[1].props.get("href"), "https://example.com")

        blockquote_html = node.children[1].to_html()
        self.assertEqual(
            blockquote_html,
            "<blockquote>Quoted text that spans multiple lines</blockquote>",
        )

        unordered_list = node.children[2]
        self.assertEqual(unordered_list.tag, "ul")
        self.assertEqual(len(unordered_list.children), 2)

        second_list_item = unordered_list.children[1]
        self.assertEqual(second_list_item.tag, "li")
        self.assertEqual(len(second_list_item.children), 2)
        self.assertEqual(second_list_item.children[1].tag, "i")
        self.assertEqual(second_list_item.children[1].value, "italic")
