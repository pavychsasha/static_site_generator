import copy_directory
import generator


def main():
    copy_directory.copy_from_static_to_public()

    generator.generate_pages_recursively("content", "template.html", "public")


if __name__ == "__main__":
    main()
