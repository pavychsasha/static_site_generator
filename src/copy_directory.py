import os
import shutil


def copy_directory(source: str, target: str):
    source_abs_path = os.path.abspath(source)
    target_abs_path = os.path.abspath(target)

    for file in os.listdir(source_abs_path):
        file_path = os.path.join(
            source_abs_path,
            file,
        )

        new_target = os.path.join(target_abs_path, file)
        if os.path.isfile(file_path):
            shutil.copy(file_path, new_target)
        else:
            os.mkdir(new_target)
            copy_directory(file_path, new_target)


def copy_from_static_to_public(
    static_path: str = "static", public_path: str = "public"
):
    if os.path.exists(os.path.abspath(public_path)):
        shutil.rmtree(public_path)

    os.mkdir(public_path)

    copy_directory(static_path, public_path)
