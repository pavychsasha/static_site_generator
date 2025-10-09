import sys

import copy_directory
import generator


def main():
    basepath = sys.argv[1] if len(sys.argv) >= 2 else "/"
    public_folder = "docs"
    copy_directory.copy_from_static_to_public(public_path="docs")

    generator.generate_pages_recursively(
        "content",
        "template.html",
        public_folder,
        basepath,
    )


if __name__ == "__main__":
    main()
