from typing import BinaryIO


def read_text_file(file: BinaryIO) -> str:
    """
    Read a text file and return its content as a string.

    The function accepts file-like objects, including
    Streamlit UploadedFile objects.
    """

    content = file.getvalue()

    try:
        return content.decode("utf-8")
    except UnicodeDecodeError:
        return content.decode("latin-1")