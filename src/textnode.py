import enum


class TextType(enum.Enum):
    PLAIN = "plain"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    LINK = "link"
    IMAGE = "image"
    LIST_ELEMENT = "list_element"


class BlockType(enum.Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


class TextNode:
    def __init__(self, text: str, text_type: TextType, url: str | None = None):
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self, o):
        if isinstance(o, TextNode):
            return all(
                getattr(self, p) == getattr(o, p) for p in ["text", "text_type", "url"]
            )
        return False

    def __repr__(self):
        return f"{self.__class__.__name__}({self.text}, {self.text_type.value}, {
            self.url
        })"
