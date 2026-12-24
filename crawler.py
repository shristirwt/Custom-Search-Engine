import time
import requests

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser
from collections import deque


USER_AGENT = "CustomSearchEngine"
MAX_PAGES_LIMIT = 100


def normalize_url(url):
    try:
        parsed = urlsplit(url.strip())

        if parsed.scheme not in ("http", "https"):
            return None

        if not parsed.hostname or parsed.username or parsed.password:
            return None

        return urlunsplit((
            parsed.scheme,
            parsed.netloc.lower(),
            parsed.path or "/",
            parsed.query,
            ""
        ))

    except ValueError:
        return None


def get_origin(url):
    parsed = urlsplit(url)
    return parsed.scheme, parsed.netloc


def fetch_page(url, request, allowed_origin, robots):
    # Allow at most five redirects.
    for _ in range(6):

        if get_origin(url) != allowed_origin:
            return None

        if not robots.can_fetch(USER_AGENT, url):
            print(f"Blocked by robots.txt: {url}")
            return None

        response = request(url)

        if response is None:
            return None

        if response.status_code in (301, 302, 303, 307, 308):

            location = response.headers.get("Location")

            if not location:
                return None

            try:
                url = normalize_url(urljoin(url, location))
            except ValueError:
                return None

            if not url:
                return None

            continue

        if response.status_code != 200:
            return None

        content_type = response.headers.get("Content-Type", "")

        if "text/html" not in content_type.lower():
            return None

        return response.text, url

    return None


def extract_links(html, base_url, allowed_origin):
    soup = BeautifulSoup(html, "html.parser")
    links = set()

    for link in soup.find_all("a", href=True):
        try:
            absolute_url = urljoin(base_url, link["href"])
            clean_url = normalize_url(absolute_url)
        except ValueError:
            continue

        if clean_url and get_origin(clean_url) == allowed_origin:
            links.add(clean_url)

    return sorted(links)


def extract_text(html):
    soup = BeautifulSoup(html, "html.parser")

    title = soup.title.get_text(strip=True) if soup.title else ""

    for element in soup(["script", "style", "noscript"]):
        element.decompose()

    text = soup.get_text(separator=" ", strip=True)

    return title, text


def crawl(start_url, max_pages=60, delay=1.0):
    start_url = normalize_url(start_url)

    if not start_url:
        raise ValueError("Invalid starting URL")

    if not 1 <= max_pages <= MAX_PAGES_LIMIT:
        raise ValueError("max_pages must be between 1 and 100")

    delay = max(1.0, delay)

    allowed_origin = get_origin(start_url)

    queue = deque([start_url])
    discovered = {start_url}
    visited = set()
    indexed_urls = set()

    documents = {}
    failed_pages = 0

    with requests.Session() as session:

        session.headers.update({
            "User-Agent": f"{USER_AGENT}/1.0"
        })

        def request(url):
            time.sleep(delay)

            try:
                return session.get(
                    url,
                    timeout=10,
                    allow_redirects=False
                )

            except requests.RequestException as e:
                print(f"Error fetching {url}: {e}")
                return None

        # Load robots.txt.
        robots_url = urljoin(start_url, "/robots.txt")
        robots_response = request(robots_url)

        robots = RobotFileParser()
        robots.set_url(robots_url)

        if robots_response is None:
            print("Unable to verify robots.txt. Crawl stopped.")
            return {}

        if robots_response.status_code == 200:
            robots.parse(robots_response.text.splitlines())

        elif robots_response.status_code in (404, 410):
            robots.parse([])

        else:
            print("Unable to verify crawling permissions.")
            return {}

        delay = max(
            delay,
            robots.crawl_delay(USER_AGENT) or 0
        )

        # BFS crawling.
        while queue and len(visited) < max_pages:

            current_url = queue.popleft()

            if current_url in visited or current_url in indexed_urls:
                continue

            visited.add(current_url)

            print(f"Crawling: {current_url}")

            page = fetch_page(
                current_url,
                request,
                allowed_origin,
                robots
            )

            if page is None:
                failed_pages += 1
                continue

            html, final_url = page

            if final_url in indexed_urls:
                continue

            indexed_urls.add(final_url)

            title, text = extract_text(html)

            documents[len(documents) + 1] = {
                "url": final_url,
                "title": title,
                "text": text
            }

            links = extract_links(
                html,
                final_url,
                allowed_origin
            )

            for link in links:
                if link not in discovered:
                    discovered.add(link)
                    queue.append(link)

    print("\nCrawl Statistics")
    print(f"Pages discovered: {len(discovered)}")
    print(f"Pages successfully crawled: {len(documents)}")
    print(f"Pages failed/skipped: {failed_pages}")

    return documents