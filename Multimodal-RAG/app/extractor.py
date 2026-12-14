
import io

import httpx
import cairosvg

from pathlib import Path
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from PIL import Image

from app.config import settings
from app.vision import VisionProcessor
from app.utils import make_id, is_public_host

class AssetManager:

    def __init__(self, asset_dir):

        self.asset_dir = asset_dir

        self.asset_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.client = httpx.Client(
            timeout=settings.REQUEST_TIMEOUT,
            follow_redirects=False
        )

    def download(self, url, allowed_hosts):

        parsed = urlparse(url)

        host = (parsed.hostname or "").lower()

        if host not in allowed_hosts:
            return None

        if parsed.scheme != "https":
            return None

        if not is_public_host(host):
            return None

        try:

            response = self.client.get(url)

            if response.status_code in (
                301, 302, 303, 307, 308
            ):

                # Do not follow unvalidated external redirects.
                return None

            response.raise_for_status()

            content_type = response.headers.get(
                "content-type", ""
            ).split(";")[0].lower()

            if not content_type.startswith("image/"):
                return None

            max_size = (
                settings.MAX_IMAGE_SIZE_MB
                * 1024
                * 1024
            )

            if len(response.content) > max_size:
                return None

            image = Image.open(
                io.BytesIO(response.content)
            )

            image.verify()

            image_id = make_id(url)

            extension = (
                ".png"
                if content_type == "image/png"
                else ".jpg"
            )

            path = self.asset_dir / (image_id + extension)

            path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            path.write_bytes(
                response.content
            )

            return str(path)

        except Exception as error:

            print("[IMAGE ERROR]", url, error)

            return None


class ContentExtractor:

    def __init__(self, asset_dir):

        self.assets = AssetManager(asset_dir)

        self.vision = VisionProcessor()

    def extract_table(self, table):

        rows = []

        for tr in table.find_all("tr"):

            cells = [
                cell.get_text(" ", strip=True)
                for cell in tr.find_all(
                    ["th", "td"],
                    recursive=False
                )
            ]

            if cells:
                rows.append(cells)

        return {
            "rows": rows,
            "text": "\n".join(
                " | ".join(row)
                for row in rows
            )
        }

    def extract(self, url, html, allowed_hosts):

        soup = BeautifulSoup(
            html,
            "lxml"
        )

        for tag in soup.select(
            "script, style, noscript, "
            "nav, footer, form, button, "
            "input, template"
        ):

            tag.decompose()

        title = (
            soup.title.get_text(" ", strip=True)
            if soup.title
            else url
        )

        main = (
            soup.find("main")
            or soup.find("article")
            or soup.body
            or soup
        )

        page_id = make_id(url)

        objects = []

        relationships = []

        headings = []

        current_section = page_id

        previous_object = None

        def add_object(
            content_type,
            content,
            object_id,
            parent_id=None
        ):

            nonlocal previous_object

            if parent_id is None:
                parent_id = current_section

            obj = {
                "id": object_id,
                "type": content_type,
                "content": content,
                "parent_id": parent_id,
                "section_id": current_section,
                "source_url": url,
                "page_title": title
            }

            objects.append(obj)

            relationships.append({
                "source_id": parent_id,
                "target_id": object_id,
                "type": "contains"
            })

            if previous_object:

                relationships.append({
                    "source_id": previous_object,
                    "target_id": object_id,
                    "type": "follows"
                })

            previous_object = object_id

            return obj

        for element in main.find_all([
            "h1", "h2", "h3", "h4",
            "p", "li", "blockquote", "pre",
            "table", "img", "svg", "figure"
        ]):

            tag = element.name

            # Process figures once to avoid duplicate image extraction.
            if tag == "img" and element.find_parent("figure"):
                continue

            if tag == "figure":

                img = element.find("img")

                if not img:
                    continue

                element = element
                image_element = img

                src = (
                    image_element.get("src")
                    or image_element.get("data-src")
                    or image_element.get("data-lazy-src")
                )

                if not src:
                    continue

                src = urljoin(url, src)

                alt = image_element.get("alt", "")

                caption_element = element.find("figcaption")

                caption = (
                    caption_element.get_text(" ", strip=True)
                    if caption_element
                    else ""
                )

                asset_path = self.assets.download(
                    src,
                    allowed_hosts
                )

                context = (
                    f"Page: {title}\n"
                    f"Section: {current_section}\n"
                    f"Alt: {alt}\n"
                    f"Caption: {caption}"
                )

                description = (
                    self.vision.describe_image(
                        asset_path,
                        context
                    )
                    if asset_path
                    else ""
                )

                object_id = make_id(
                    url + src
                )

                add_object(
                    "image",
                    {
                        "src": src,
                        "alt": alt,
                        "caption": caption,
                        "description": description,
                        "local_path": asset_path
                    },
                    object_id
                )

                continue

            if tag in ("h1", "h2", "h3", "h4"):

                text = element.get_text(
                    " ",
                    strip=True
                )

                if not text:
                    continue

                level = int(tag[1])

                while (
                    headings
                    and headings[-1]["level"] >= level
                ):
                    headings.pop()

                parent_id = (
                    headings[-1]["id"]
                    if headings
                    else page_id
                )

                object_id = make_id(
                    url + text + str(len(objects))
                )

                objects.append({
                    "id": object_id,
                    "type": "heading",
                    "text": text,
                    "level": level,
                    "parent_id": parent_id,
                    "section_id": object_id,
                    "source_url": url,
                    "page_title": title
                })

                relationships.append({
                    "source_id": parent_id,
                    "target_id": object_id,
                    "type": "contains"
                })

                headings.append({
                    "level": level,
                    "id": object_id,
                    "title": text
                })

                current_section = object_id

                previous_object = object_id

                continue

            if tag in ("p", "li", "blockquote", "pre"):

                text = element.get_text(
                    "\n" if tag == "pre" else " ",
                    strip=True
                )

                if not text:
                    continue

                content_type = {
                    "p": "text",
                    "li": "list_item",
                    "blockquote": "quote",
                    "pre": "code"
                }[tag]

                object_id = make_id(
                    url + str(len(objects)) + text
                )

                add_object(
                    content_type,
                    {"text": text},
                    object_id
                )

            elif tag == "table":

                table = self.extract_table(
                    element
                )

                if not table["text"]:
                    continue

                caption_element = element.find(
                    "caption"
                )

                caption = (
                    caption_element.get_text(
                        " ",
                        strip=True
                    )
                    if caption_element
                    else ""
                )

                object_id = make_id(
                    url + str(len(objects)) + table["text"]
                )

                add_object(
                    "table",
                    {
                        **table,
                        "caption": caption
                    },
                    object_id
                )

            elif tag == "img":

                src = (
                    element.get("src")
                    or element.get("data-src")
                    or element.get("data-lazy-src")
                )

                if not src:
                    continue

                src = urljoin(url, src)

                alt = element.get("alt", "")

                asset_path = self.assets.download(
                    src,
                    allowed_hosts
                )

                caption = ""

                context = (
                    f"Page: {title}\n"
                    f"Section: {current_section}\n"
                    f"Alt: {alt}"
                )

                description = (
                    self.vision.describe_image(
                        asset_path,
                        context
                    )
                    if asset_path
                    else ""
                )

                object_id = make_id(
                    url + src
                )

                add_object(
                    "image",
                    {
                        "src": src,
                        "alt": alt,
                        "caption": caption,
                        "description": description,
                        "local_path": asset_path
                    },
                    object_id
                )

            elif tag == "svg":

                svg_source = str(element)

                svg_text = element.get_text(
                    " ",
                    strip=True
                )

                object_id = make_id(
                    url + svg_source
                )

                content = {
                    "svg_text": svg_text,
                    "svg_source": svg_source,
                    "description": "",
                    "local_path": None
                }

                try:

                    png_data = cairosvg.svg2png(
                        bytestring=svg_source.encode(),
                        output_width=1200
                    )

                    asset_path = (
                        self.assets.asset_dir / (object_id + ".png")
                    )

                    asset_path.write_bytes(
                        png_data
                    )

                    content["local_path"] = str(
                        asset_path
                    )

                    content["description"] = (
                        self.vision.describe_image(
                            str(asset_path),
                            (
                                f"Page: {title}\n"
                                f"Section: {current_section}\n"
                                f"SVG labels: {svg_text}"
                            )
                        )
                    )

                except Exception as error:

                    print("[SVG ERROR]", error)

                add_object(
                    "diagram",
                    content,
                    object_id
                )

        return {
            "id": page_id,
            "url": url,
            "title": title,
            "objects": objects,
            "relationships": relationships
        }
