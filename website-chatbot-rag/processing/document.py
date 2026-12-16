
from dataclasses import dataclass, asdict


@dataclass
class Document:

    content: str
    source: str
    title: str = ""

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(data):
        return Document(
            content=data["content"],
            source=data["source"],
            title=data.get("title", "")
        )
