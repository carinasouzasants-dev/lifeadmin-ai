from io import BytesIO

class FakeUploadedFile(BytesIO):
    def __init__(self, content: bytes, name: str):
        super().__init__(content)
        self.name = name
