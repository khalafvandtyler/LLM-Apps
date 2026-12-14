
import io
import base64

from PIL import Image
from litellm import completion

from app.config import settings


class VisionProcessor:

    def __init__(self):

        self.enabled = settings.ENABLE_VISION

    def describe_image(
        self,
        image_path,
        context=""
    ):

        if not self.enabled or not image_path:
            return ""

        try:

            image = Image.open(
                image_path
            ).convert("RGB")

            image.thumbnail((1600, 1600))

            buffer = io.BytesIO()

            image.save(
                buffer,
                format="JPEG",
                quality=85
            )

            encoded = base64.b64encode(
                buffer.getvalue()
            ).decode("utf-8")

            prompt = f"""
You are an expert multimodal document analysis system.

Analyze this image for a retrieval augmented generation
knowledge base.

WEBPAGE CONTEXT:
{context}

Analyze the visual and return the following sections:

IMAGE TYPE:
Choose photograph, screenshot, chart, graph, table,
architecture diagram, flowchart, infographic, or other.

DESCRIPTION:
Describe what the image represents.

VISIBLE TEXT:
Extract readable labels, titles, legends and annotations.
Do not invent unreadable text.

ENTITIES:
List the important components, objects or concepts.

RELATIONSHIPS:
Describe connections between components.
For diagrams, explain arrows, direction, dependencies
and data flow where visible.

KEY INFORMATION:
Summarize the important information that someone
might search for.

Be accurate. Clearly distinguish visible facts from
interpretations. Do not invent relationships.
"""

            response = completion(

                model=settings.VISION_MODEL,

                api_base=settings.VISION_API_BASE,

                api_key=settings.VISION_API_KEY,

                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": (
                                        "data:image/jpeg;base64,"
                                        + encoded
                                    )
                                }
                            }
                        ]
                    }
                ],

                temperature=0.1,

                max_tokens=1000
            )

            return (
                response.choices[0].message.content
                or ""
            )

        except Exception as error:

            print("[VISION ERROR]", error)

            return ""
