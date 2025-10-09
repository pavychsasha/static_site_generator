import re

import htmlnode
import textnode
import extractors


def text_node_to_html_node(text_node: textnode.TextNode) -> htmlnode.LeafNode:
    res_kwargs = {"value": text_node.text}
    match text_node.text_type:
        case textnode.TextType.PLAIN:
            res_kwargs["tag"] = None
        case textnode.TextType.BOLD:
            res_kwargs["tag"] = "b"
        case textnode.TextType.ITALIC:
            res_kwargs["tag"] = "i"
        case textnode.TextType.CODE:
            res_kwargs["tag"] = "code"
            res_kwargs["value"] = text_node.text.strip("`")
        case textnode.TextType.LINK:
            res_kwargs["tag"] = "a"
            res_kwargs["props"] = {"href": text_node.url}
        case textnode.TextType.IMAGE:
            res_kwargs["tag"] = "img"
            res_kwargs["value"] = ""
            res_kwargs["props"] = {"src": text_node.url, "alt": text_node.text}
        case _:
            raise ValueError("text_node should be an instance of TextNode enum")

    return htmlnode.LeafNode(**res_kwargs)


def convert_inline_text_to_html_nodes(text: str) -> list[htmlnode.HtmlNode]:
    text_nodes = text_to_textnodes(text.replace("\n", " "))
    return [text_node_to_html_node(text_node) for text_node in text_nodes]


def get_list_node(value: str, tag="ul") -> htmlnode.ParentNode:
    return htmlnode.ParentNode(
        tag=tag,
        children=extractors.get_list_children(value),
    )


def _strip_quote_prefix(block: str) -> str:
    lines = []
    for line in block.split("\n"):
        line = line.lstrip()
        if line.startswith(">"):
            # remove the marker and a single following space if present
            line = line[1:]
            if line.startswith(" "):
                line = line[1:]
        lines.append(line)
    return "\n".join(lines)


def block_node_to_html_node(block_node: str, block_type: textnode.BlockType):
    res_kwargs = {}

    match block_type:
        case textnode.BlockType.CODE:
            return extractors.get_code_block_html_node(block_node)
        case textnode.BlockType.UNORDERED_LIST:
            return get_list_node(block_node, "ul")
        case textnode.BlockType.ORDERED_LIST:
            return get_list_node(block_node, "ol")
        case textnode.BlockType.PARAGRAPH:
            res_kwargs["tag"] = "p"
            block_node = block_node
        case textnode.BlockType.HEADING:
            heading_num = len(block_node) - len(block_node.lstrip("#"))
            res_kwargs["tag"] = f"h{heading_num}"
            block_node = block_node[heading_num + 1 :]
        case textnode.BlockType.QUOTE:
            res_kwargs["tag"] = "blockquote"
            block_node = _strip_quote_prefix(block_node)

        case _:
            raise ValueError("block_node should be an instance of BlockType enum")

    res_kwargs["children"] = convert_inline_text_to_html_nodes(block_node)
    return htmlnode.ParentNode(**res_kwargs)


def _convert_text_with_delimeter(
    text: str,
    delimeter: str,
    target_type: textnode.TextType,
) -> str:
    res = []
    sections = text.split(delimeter)

    if len(sections) % 2 == 0:
        raise ValueError("closing delimeter was not found")

    for i in range(len(sections)):
        if sections[i] == "":
            continue
        if i % 2 == 0:
            res.append(textnode.TextNode(sections[i], textnode.TextType.PLAIN))
        else:
            res.append(textnode.TextNode(sections[i], target_type))
    return res


def split_nodes_delimeter(
    old_nodes: list[textnode.TextNode],
    delimeter: str,
    text_type: textnode.TextType,
) -> list[textnode.TextNode]:
    result = []
    for old_node in old_nodes:
        if (
            old_node.text_type != textnode.TextType.PLAIN
            or delimeter not in old_node.text
        ):
            result.append(old_node)
            continue
        result.extend(
            _convert_text_with_delimeter(
                old_node.text,
                delimeter,
                text_type,
            )
        )

    return result


def split_nodes_link(old_nodes: list[textnode.TextNode], is_image=False):
    result = []
    for node in old_nodes:
        if node.text_type != textnode.TextType.PLAIN:
            result.append(node)
            continue
        if not node.text:
            continue

        matches = extractors.extract_markdown_link(node.text, is_image)
        if not matches:
            result.append(node)
            continue

        txt = node.text
        target_link_type = (
            textnode.TextType.IMAGE if is_image else textnode.TextType.LINK
        )
        for alt, link in matches:
            delimiter = f"![{alt}]({link})" if is_image else f"[{alt}]({link})"
            if delimiter not in txt:
                break
            before, remainder = txt.split(delimiter, 1)
            result.append(textnode.TextNode(before, text_type=textnode.TextType.PLAIN))
            result.append(
                textnode.TextNode(text=alt, text_type=target_link_type, url=link)
            )
            txt = remainder

        if txt:
            result.append(textnode.TextNode(txt, text_type=textnode.TextType.PLAIN))
    return result


def text_to_textnodes(text):
    type_delimeter_map = {
        textnode.TextType.BOLD: "**",
        textnode.TextType.ITALIC: "_",
        textnode.TextType.CODE: "`",
    }

    res = [textnode.TextNode(text=text, text_type=textnode.TextType.PLAIN)]
    for text_type, delimeter in type_delimeter_map.items():
        if delimeter in text:
            res = split_nodes_delimeter(res, delimeter, text_type)

    res = split_nodes_link(res, True)
    res = split_nodes_link(res)
    return res


def markdown_to_blocks(markdown: str) -> list[str]:
    blocks: list[str] = []
    current: list[str] = []
    in_fence = False

    for raw_line in markdown.splitlines():
        line = raw_line.rstrip("\n")
        fence_line = line.strip()
        if fence_line.startswith("```"):
            if in_fence:
                current.append(line)
                blocks.append("\n".join(current).strip("\n"))
                current = []
                in_fence = False
                continue
            in_fence = True
            if current:
                blocks.append("\n".join(current).strip("\n"))
                current = []
        if not in_fence and fence_line == "":
            if current:
                blocks.append("\n".join(current).strip("\n"))
                current = []
            continue
        current.append(line)

    if current:
        blocks.append("\n".join(current).strip("\n"))
    return [block for block in blocks if block]


def block_to_block_type(text_block: str) -> textnode.BlockType:
    lines = text_block.split("\n")

    if len(lines) == 1 and text_block.startswith("#"):
        prefix, _, remainder = text_block.partition(" ")
        if remainder and set(prefix) == {"#"} and 1 <= len(prefix) <= 6:
            return textnode.BlockType.HEADING

    if text_block.strip("\n").strip().startswith("```") and text_block.strip(
        "\n"
    ).strip().endswith("```"):
        return textnode.BlockType.CODE

    if all(line.startswith(">") for line in lines):
        return textnode.BlockType.QUOTE

    if all(line.lstrip().startswith("- ") for line in lines):
        return textnode.BlockType.UNORDERED_LIST

    if all(
        line.lstrip().startswith(f"{index}. ")
        for index, line in enumerate(lines, start=1)
    ):
        return textnode.BlockType.ORDERED_LIST

    return textnode.BlockType.PARAGRAPH


def process_block(block):
    block_type = block_to_block_type(block)
    return block_node_to_html_node(block, block_type)


def markdown_to_html_node(markdown: str) -> htmlnode.HtmlNode:
    blocks = markdown_to_blocks(markdown)
    children = []

    for block in blocks:
        children.append(process_block(block))

    return htmlnode.ParentNode(tag="div", children=children)
