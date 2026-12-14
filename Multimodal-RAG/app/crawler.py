
import time
import httpx

from collections import deque
from urllib.parse import urlparse, urljoin
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

from app.config import settings
from app.utils import (
    normalize_start_url,
    normalize_url,
    is_public_host
)


class WebsiteCrawler:

    def __init__(self, domain):

        self.start_url = normalize_start_url(domain)

        parsed = urlparse(self.start_url)

        self.root_host = parsed.hostname.lower()

        # Support www and non-www redirects.
        self.allowed_hosts = {
            self.root_host
        }

        if self.root_host.startswith("www."):
            self.allowed_hosts.add(
                self.root_host[4:]
            )
        else:
            self.allowed_hosts.add(
                "www." + self.root_host
            )

        self.visited = set()

        self.queue = deque([
            self.start_url
        ])

        self.client = httpx.Client(
            timeout=settings.REQUEST_TIMEOUT,
            follow_redirects=False,
            headers={
                "User-Agent": "MultimodalRAGBot/1.0"
            }
        )

        self.robots = None

        self.load_robots()

    def check_host(self, url):

        host = urlparse(url).hostname

        if not host:
            return False

        if host.lower() not in self.allowed_hosts:
            return False

        return is_public_host(host)

    def request(self, url, max_redirects=5):

        current_url = url

        for _ in range(max_redirects + 1):

            if not self.check_host(current_url):
                print("[BLOCKED HOST]", current_url)
                return None

            try:

                response = self.client.get(
                    current_url
                )

                if response.status_code in (
                    301, 302, 303, 307, 308
                ):

                    location = response.headers.get(
                        "location"
                    )

                    if not location:
                        return None

                    next_url = urljoin(
                        current_url,
                        location
                    )

                    if not self.check_host(next_url):
                        print("[BLOCKED REDIRECT]", next_url)
                        return None

                    current_url = next_url

                    continue

                return response

            except Exception as error:

                print(
                    "[REQUEST ERROR]",
                    current_url,
                    str(error)
                )

                return None

        print("[TOO MANY REDIRECTS]", url)

        return None

    def load_robots(self):

        parsed = urlparse(self.start_url)

        robots_url = (
            f"{parsed.scheme}://"
            f"{parsed.netloc}/robots.txt"
        )

        response = self.request(robots_url)

        if response is None:

            print("[ROBOTS] Could not retrieve robots.txt")

            self.robots = "unavailable"

            return

        if response.status_code in (404, 410):

            print("[ROBOTS] No robots.txt found")

            self.robots = None

            return

        if response.status_code != 200:

            print(
                "[ROBOTS] Unexpected status:",
                response.status_code
            )

            self.robots = "unavailable"

            return

        parser = RobotFileParser()

        parser.set_url(robots_url)

        parser.parse(
            response.text.splitlines()
        )

        self.robots = parser

        print("[ROBOTS] Successfully loaded")

    def allowed(self, url):

        if self.robots == "unavailable":
            return False

        if self.robots is None:
            return True

        return self.robots.can_fetch(
            "MultimodalRAGBot",
            url
        )

    def add_sitemap(self, sitemap_url, depth=0):

        if depth > 3:
            return

        response = self.request(sitemap_url)

        if not response or response.status_code != 200:
            print("[SITEMAP] Could not load:", sitemap_url)
            return

        try:

            root = ElementTree.fromstring(
                response.content
            )

            namespace = {
                "sm": "http://www.sitemaps.org/schemas/sitemap/0.9"
            }

            tag = root.tag.split("}")[-1]

            if tag == "sitemapindex":

                for sitemap in root.findall(
                    "sm:sitemap",
                    namespace
                ):

                    loc = sitemap.find(
                        "sm:loc",
                        namespace
                    )

                    if loc is not None and loc.text:

                        self.add_sitemap(
                            loc.text.strip(),
                            depth + 1
                        )

            elif tag == "urlset":

                for item in root.findall(
                    "sm:url",
                    namespace
                ):

                    loc = item.find(
                        "sm:loc",
                        namespace
                    )

                    if loc is None or not loc.text:
                        continue

                    normalized = normalize_url(
                        loc.text.strip(),
                        self.allowed_hosts
                    )

                    if normalized:
                        self.queue.append(normalized)

            print(
                "[SITEMAP] Queue size:",
                len(self.queue)
            )

        except Exception as error:

            print("[SITEMAP ERROR]", error)

    def extract_links(self, url, html):

        from bs4 import BeautifulSoup

        soup = BeautifulSoup(
            html,
            "lxml"
        )

        links = set()

        for anchor in soup.find_all(
            "a",
            href=True
        ):

            target = normalize_url(
                urljoin(url, anchor["href"]),
                self.allowed_hosts
            )

            if target:
                links.add(target)

        return links

    def render_javascript(self, url):

        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:

            browser = playwright.chromium.launch(
                headless=True
            )

            context = browser.new_context()

            page = context.new_page()

            try:

                page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=30000
                )

                return page.content()

            finally:

                browser.close()

    def crawl(self):

        parsed = urlparse(self.start_url)

        sitemap_url = (
            f"{parsed.scheme}://"
            f"{parsed.netloc}/sitemap.xml"
        )

        self.add_sitemap(sitemap_url)

        count = 0

        while self.queue and count < settings.MAX_PAGES:

            url = self.queue.popleft()

            if url in self.visited:
                continue

            self.visited.add(url)

            if not self.allowed(url):
                print("[ROBOTS BLOCKED]", url)
                continue

            print("[CRAWL]", url)

            response = self.request(url)

            if not response:
                continue

            if response.status_code >= 400:

                print(
                    "[HTTP STATUS]",
                    response.status_code,
                    url
                )

                continue

            content_type = response.headers.get(
                "content-type", ""
            ).lower()

            if "text/html" not in content_type:
                continue

            final_url = str(response.url)

            if not self.check_host(final_url):
                continue

            html = response.text

            if settings.ENABLE_JS_RENDERING:

                try:

                    html = self.render_javascript(
                        final_url
                    )

                except Exception as error:

                    print("[PLAYWRIGHT ERROR]", error)

            links = self.extract_links(
                final_url,
                html
            )

            for link in links:

                if link not in self.visited:
                    self.queue.append(link)

            print(
                "[HTML FOUND]",
                final_url,
                "| Links:",
                len(links)
            )

            yield {
                "url": final_url,
                "html": html
            }

            count += 1

            time.sleep(settings.CRAWL_DELAY)

        print(
            "[CRAWLER FINISHED] Pages:",
            count
        )

        self.client.close()
