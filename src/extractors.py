import re

import htmlnode
import converter


def get_code_block_html_node(value: str) -> htmlnode.ParentNode:
    child = htmlnode.LeafNode(
        tag="code",
        value=value.strip("\n").strip().strip("```").strip("\n") + "\n",
    )
    return htmlnode.ParentNode(tag="pre", children=[child])


def get_list_children(value: str) -> list[htmlnode.ParentNode]:
    # TODO: what we can do if there will be nested list?
    # do we need to do everything recursively?
    # Currently processing as the regular paragraph, just stripped

    list_items = value.split("\n")

    children = []
    for item in list_items:
        if not item:
            continue

        # if item startswith tab or 4 empty spaces - process it
        # separately as the separate block?
        # Right now processing each list item as inline

        # removing - or number in the beginning
        if item.startswith("- "):
            item = item[2:]
        else:
            i = 0
            while item[i].isdigit():
                i += 1
            # removing digit and . with space after
            item = item[i + 2 :]

        children.append(
            htmlnode.ParentNode(
                tag="li",
                children=converter.convert_inline_text_to_html_nodes(item),
            )
        )

    return children


def extract_markdown_link(
    text: str,
    is_image: bool = False,
) -> list[tuple[str, str]]:
    pattern = r"\!\[(.*?)\]\((.*?)\)" if is_image else r"(?<!!)\[(.*?)\]\((.*?)\)"
    return re.findall(pattern, text)


def extract_title(markdown: str):
    if not isinstance(markdown, str):
        raise TypeError("Makdown should be a string")

    if not markdown.startswith("# "):
        raise ValueError("Markdown file should have H1 header")

    return markdown.split("\n")[0].strip("# ")
