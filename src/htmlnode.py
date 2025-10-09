class HtmlNode:
    def __init__(
        self,
        tag: str | None = None,
        value: str | None = None,
        children: list | None = None,
        props: dict | None = None,
    ):
        """
        This class represent a "node" in an HTML document tree
        (like a <p> tag and its contents, or an <a> tag and its contents)
        Args:
            tag[str | None] - A string representing the
                HTML tag name (e.g. "p", "a", "h1", etc.)
            value[str | None] - A string representing the
                value of the HTML tag (e.g. the text inside a paragraph)
            children[HTMLNode | None] - A list of HTMLNode
                objects representing the children of this node
            props[dict | None] - A dictionary of key-value pairs
                representing the attributes of the HTML tag.
                For example, a link (<a> tag) might have
                {"href": "https://www.google.com"}
        """

        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError()

    def props_to_html(self):
        if not self.props:
            return ""
        res = [f'{k}="{v}"' for k, v in self.props.items()]
        return " " + " ".join(res)

    def __repr__(self):
        return f"{self.__class__.__name__}({self.tag}, {self.value}, {self.children}, {
            self.props
        })"


class LeafNode(HtmlNode):
    def __init__(self, tag: str, value: str, props: dict | None = None):
        super().__init__(tag=tag, value=value, props=props)

    def to_html(self):
        if self.value is None:
            raise ValueError("All leaf nodes must have a value")
        if self.tag is None:
            return self.value
        return f"<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>"


class ParentNode(HtmlNode):
    def __init__(self, tag: str, children: list[HtmlNode], props: dict | None = None):
        super().__init__(tag=tag, children=children, props=props)

    def to_html(self):
        if not self.tag:
            raise ValueError("tag is required for ParentNode")

        if not self.children:
            raise ValueError("children are required for ParentNode")

        children_html = "".join(child.to_html() for child in self.children)
        if self.tag:
            return f"<{self.tag}{self.props_to_html()}>{children_html}</{self.tag}>"

        return f"{children_html}"
