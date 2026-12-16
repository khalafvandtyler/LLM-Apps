
from bs4 import BeautifulSoup
from pypdf import PdfReader
from io import BytesIO
import re


class ContentExtractor:

    def extract(self, response):

        content_type = response.headers.get(
            "Content-Type", ""
        ).lower()

        if "application/pdf" in content_type:
            return self.extract_pdf(response.content)

        if "text/html" in content_type:
            return self.extract_html(response.text)

        return "", ""

    def extract_html(self, html):

        soup = BeautifulSoup(html, "html.parser")

        title = ""

        if soup.title:
            title = soup.title.get_text(strip=True)

        # Remove irrelevant elements
        for element in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "noscript",
            "svg",
            "iframe",
            "form"
        ]):
            element.decompose()

        # Prefer main article content when available
        main = (
            soup.find("main")
            or soup.find("article")
            or soup.body
            or soup
        )

        text = main.get_text(
            separator=" ",
            strip=True
        )

        text = self.clean_text(text)

        # JavaScript applications often send an almost-empty HTML shell to
        # basic HTTP clients. Use SEO metadata as a useful fallback so those
        # pages still contribute their title and summary to the knowledge base.
        if not text:
            description = ""
            for selector in (
                'meta[name="description"]',
                'meta[property="og:description"]',
                'meta[name="twitter:description"]',
            ):
                meta = soup.select_one(selector)
                if meta and meta.get("content", "").strip():
                    description = meta["content"].strip()
                    break

            text = self.clean_text(" ".join((title, description)))

        return text, title

    def extract_pdf(self, pdf_content):

        try:
            reader = PdfReader(
                BytesIO(pdf_content)
            )

            text = []

            for page in reader.pages:
                page_text = page.extract_text()

                if page_text:
                    text.append(page_text)

            return self.clean_text(
                " ".join(text)
            ), "PDF Document"

        except Exception as error:
            print(f"PDF extraction error: {error}")
            return "", ""

    @staticmethod
    def clean_text(text):

        text = re.sub(r"\s+", " ", text)

        return text.strip()
