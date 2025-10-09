import os
import converter
import extractors


def _modify_content_to_basepath(content: str, basepath: str) -> str:
    return content.replace('href="/', f'href="{basepath}').replace(
        'src="/', f'src="{basepath}'
    )


def generate_page(
    from_path: str,
    template_path: str,
    dest_path: str,
    basepath: str = "/",
):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    abs_from_path = os.path.abspath(from_path)
    abs_template_path = os.path.abspath(template_path)
    abs_dest_path = os.path.abspath(dest_path)

    with (
        open(abs_from_path, "r") as from_file,
        open(abs_template_path, "r") as template_file,
    ):
        markdown_content = from_file.read()
        template_content = template_file.read()

    html_content = converter.markdown_to_html_node(markdown_content).to_html()

    html_title = extractors.extract_title(markdown_content)
    generated_html = template_content.replace(
        "{{ Title }}",
        html_title,
    ).replace("{{ Content }}", html_content)
    os.makedirs(os.path.dirname(abs_dest_path), exist_ok=True)
    with open(abs_dest_path, "w+") as dest_file:
        dest_file.write(_modify_content_to_basepath(generated_html, basepath))


def generate_pages_recursively(
    dir_path_content: str,
    template_path: str,
    dest_dir_path: str,
    basepath: str = "/",
):
    content_abs_path = os.path.abspath(dir_path_content)
    template_abs_path = os.path.abspath(template_path)
    dest_abs_path = os.path.abspath(dest_dir_path)

    for file in os.listdir(content_abs_path):
        content_file_path = os.path.join(content_abs_path, file)
        dest_file_path = os.path.join(
            dest_abs_path,
            file.replace(".md", ".html"),
        )
        if os.path.isfile(content_file_path):
            generate_page(
                content_file_path, template_abs_path, dest_file_path, basepath
            )
        else:
            generate_pages_recursively(
                content_file_path, template_abs_path, dest_file_path, basepath
            )
