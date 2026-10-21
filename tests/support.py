from io import BytesIO


class FakeUploadedFile(BytesIO):
    """Minimal stand-in for a Streamlit uploaded file."""

    def __init__(self, content: bytes, name: str):
        super().__init__(content)
        self.name = name
