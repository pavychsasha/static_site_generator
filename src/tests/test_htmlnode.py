import unittest
from htmlnode import HtmlNode, LeafNode, ParentNode


class TestHtmlNode(unittest.TestCase):
    def test_props_to_html_preserves_values(self):
        node = HtmlNode(
            tag="a",
            value="TestA",
            props={
                "href": "https://test.test",
                "target": "_blank",
            },
        )
        self.assertEqual(node.tag, "a")
        self.assertEqual(node.value, "TestA")
        self.assertIsNone(node.children)
        self.assertEqual(
            node.props_to_html(),
            ' href="https://test.test" target="_blank"',
        )


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_a_with_props(self):
        node = LeafNode("a", "Click me!", {"href": "https://test.test"})
        self.assertEqual(node.to_html(), '<a href="https://test.test">Click me!</a>')

    def test_leaf_without_value_raises_valueerror(self):
        node = LeafNode("a", None, {"href": "https://test.test"})
        with self.assertRaises(ValueError):
            node.to_html()

    def test_leaf_without_tag_returns_raw_value(self):
        node = LeafNode(None, "raw text")
        self.assertEqual(node.to_html(), "raw text")


class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_parent_with_props_renders_attributes(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode(
            "div",
            [child_node],
            props={"class": "wrapper", "data-test": "value"},
        )
        self.assertEqual(
            parent_node.to_html(),
            '<div class="wrapper" data-test="value"><span>child</span></div>',
        )

    def test_parent_missing_tag_raises(self):
        parent = ParentNode(None, [LeafNode("span", "child")])
        with self.assertRaises(ValueError):
            parent.to_html()

    def test_parent_missing_children_raises(self):
        parent = ParentNode("div", None)
        with self.assertRaises(ValueError):
            parent.to_html()
