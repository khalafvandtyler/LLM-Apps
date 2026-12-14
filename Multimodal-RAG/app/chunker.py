
from app.config import settings
from app.utils import make_id


class SemanticChunker:

    def __init__(self):

        self.chunk_size = settings.CHUNK_SIZE
        self.overlap = settings.CHUNK_OVERLAP

    def object_to_text(self, obj):

        content = obj.get("content", {})

        content_type = obj["type"]

        if content_type == "heading":
            return obj.get("text", "")

        if content_type in (
            "text",
            "list_item",
            "quote",
            "code"
        ):
            return content.get("text", "")

        if content_type == "table":

            rows = content.get("rows", [])

            return (
                "Table caption: "
                + content.get("caption", "")
                + "\n"
                + "\n".join(
                    " | ".join(row)
                    for row in rows
                )
            )

        if content_type == "image":

            return "\n".join([
                "Image",
                "Alt text: " + content.get("alt", ""),
                "Caption: " + content.get("caption", ""),
                "Visual description: " + content.get(
                    "description", ""
                )
            ])

        if content_type == "diagram":

            return "\n".join([
                "Diagram",
                "SVG labels: " + content.get("svg_text", ""),
                "Visual description: " + content.get(
                    "description", ""
                )
            ])

        return ""

    def split_text(self, text):

        words = text.split()

        if not words:
            return []

        chunks = []

        start = 0

        while start < len(words):

            end = min(
                start + self.chunk_size,
                len(words)
            )

            chunks.append(
                " ".join(words[start:end])
            )

            if end == len(words):
                break

            start = max(
                start + 1,
                end - self.overlap
            )

        return chunks

    def create_chunks(self, page):

        chunks = []

        heading_map = {
            obj["id"]: obj.get("text", "")
            for obj in page["objects"]
            if obj["type"] == "heading"
        }

        for obj in page["objects"]:

            content_type = obj["type"]

            # Headings provide context but are not independently
            # indexed as ordinary content chunks.
            if content_type == "heading":
                continue

            text = self.object_to_text(obj)

            if not text.strip():
                continue

            section_id = obj.get("section_id")

            section_title = heading_map.get(
                section_id,
                page["title"]
            )

            prefix = (
                f"Website: {page['url']}\n"
                f"Page: {page['title']}\n"
                f"Section: {section_title}\n"
                f"Content type: {content_type}\n"
            )

            for index, part in enumerate(
                self.split_text(text)
            ):

                chunk_text = prefix + part

                chunk_id = make_id(
                    obj["id"]
                    + str(index)
                    + chunk_text
                )

                chunks.append({

                    "id": chunk_id,

                    "text": chunk_text,

                    "object_id": obj["id"],

                    "parent_id": obj.get("parent_id"),

                    "section_id": section_id,

                    "page_id": page["id"],

                    "url": page["url"],

                    "page_title": page["title"],

                    "content_type": content_type,

                    "asset_path": obj.get(
                        "content", {}
                    ).get("local_path")

                })

        return chunks
