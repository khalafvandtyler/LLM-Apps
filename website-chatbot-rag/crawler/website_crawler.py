
import requests
import socket
import ipaddress
import time

from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag

from crawler.content_extractor import ContentExtractor
from processing.document import Document

from config.settings import (
    MAX_PAGES,
    REQUEST_TIMEOUT,
    REQUEST_DELAY
)


class WebsiteCrawler:

    def __init__(self):

        self.extractor = ContentExtractor()

        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": "WebsiteKnowledgeBot/1.0"
        })

        self.visited = set()

    def validate_url(self, url):

        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            raise ValueError("Only HTTP and HTTPS are allowed")

        if not parsed.hostname:
            raise ValueError("Invalid hostname")

        # Avoid credentials embedded in URLs
        if parsed.username or parsed.password:
            raise ValueError("URL credentials are not allowed")

        port = parsed.port or (
            443 if parsed.scheme == "https" else 80
        )

        addresses = socket.getaddrinfo(
            parsed.hostname,
            port,
            type=socket.SOCK_STREAM
        )

        if not addresses:
            raise ValueError("Hostname did not resolve")

        for address in addresses:

            ip = ipaddress.ip_address(
                address[4][0]
            )

            if not ip.is_global:
                raise ValueError(
                    "Private or non-public IP blocked"
                )

        return parsed

    def safe_get(self, url):

        # Follow redirects manually so every destination is checked before
        # making a request (requests' automatic redirects bypass that check).
        current_url = url
        for _ in range(6):
            self.validate_url(current_url)

            response = self.session.get(
                current_url,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=False,
                stream=True
            )

            if response.is_redirect:
                location = response.headers.get("Location")
                response.close()
                if not location:
                    return None
                current_url = urljoin(current_url, location)
                continue

            response.url = current_url
            break
        else:
            return None

        # Limit download size to 10 MB
        content_length = response.headers.get(
            "Content-Length"
        )

        if content_length:
            try:
                if int(content_length) > 10 * 1024 * 1024:
                    response.close()
                    return None
            except ValueError:
                response.close()
                return None

        content = bytearray()

        try:
            for block in response.iter_content(65536):

                content.extend(block)

                if len(content) > 10 * 1024 * 1024:
                    response.close()
                    return None

            response._content = bytes(content)
            return response

        except Exception:
            response.close()
            raise

    def crawl(self, start_url):

        start = self.validate_url(start_url)

        base_host = start.hostname.lower()

        queue = deque([start_url])

        documents = []
        denied_status = None

        self.visited = set()

        while queue and len(self.visited) < MAX_PAGES:

            current_url = queue.popleft()

            current_url, _ = urldefrag(current_url)

            current_url = current_url.rstrip("/")

            if current_url in self.visited:
                continue

            parsed = self.validate_url(current_url)

            if parsed.hostname.lower() != base_host:
                continue

            self.visited.add(current_url)

            print(f"Crawling: {current_url}")

            try:

                response = self.safe_get(current_url)

                if response is None:
                    continue

                if response.status_code != 200:
                    if response.status_code in (401, 403):
                        denied_status = response.status_code
                    response.close()
                    continue

                # A site's canonical host may differ from the URL the user
                # entered (for example, www.example.com -> example.com).
                if current_url == start_url.rstrip("/"):
                    base_host = urlparse(response.url).hostname.lower()

                text, title = self.extractor.extract(
                    response
                )

                if text:

                    documents.append(
                        Document(
                            content=text,
                            source=current_url,
                            title=title
                        )
                    )

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if "text/html" in content_type:

                    from bs4 import BeautifulSoup

                    soup = BeautifulSoup(
                        response.text,
                        "html.parser"
                    )

                    for link in soup.find_all(
                        "a",
                        href=True
                    ):

                        next_url = urljoin(
                            current_url,
                            link["href"]
                        )

                        next_url, _ = urldefrag(next_url)

                        next_parsed = urlparse(next_url)

                        if (
                            next_parsed.hostname
                            and next_parsed.hostname.lower() == base_host
                            and next_parsed.scheme in ("http", "https")
                        ):

                            normalized = next_url.rstrip("/")

                            if (
                                normalized not in self.visited
                                and normalized not in queue
                            ):
                                queue.append(normalized)

                response.close()

                time.sleep(REQUEST_DELAY)

            except Exception as error:

                print(
                    f"Error crawling {current_url}: {error}"
                )

        if not documents and denied_status:
            raise ValueError(
                f"The website returned HTTP {denied_status} (access denied) "
                "to the crawler. The site may restrict automated requests. "
                "Ask the site owner to allow your crawler or provide an "
                "authorized content source."
            )

        print(
            f"Crawling completed: {len(documents)} documents"
        )

        return documents
