import pytest
import requests

from types import SimpleNamespace

from search_engine.crawler import normalize_url, extract_text, crawl


BASE_URL = "https://example.test"


def response(text="", status=200, headers=None):

    return SimpleNamespace(
        status_code=status,
        text=text,
        headers=(
            headers if headers is not None
            else {"Content-Type": "text/html"}
        )
    )


@pytest.fixture
def mock_website(monkeypatch):

    routes = {

        f"{BASE_URL}/robots.txt": response(
            "User-agent: *\n"
            "Disallow: /private\n"
            "Crawl-delay: 2"
        ),

        f"{BASE_URL}/": response(
            """
            <html>
                <title>Home</title>

                <a href="/a#first">Page A</a>
                <a href="/a#second">Page A again</a>
                <a href="/private">Private page</a>
                <a href="https://external.test/">
                    External page
                </a>
            </html>
            """
        ),

        f"{BASE_URL}/a": response(
            "<title>Page A</title><p>Python tutorial</p>"
        )
    }

    requested_urls = []
    delays = []

    def fake_get(self, url, **kwargs):

        requested_urls.append(url)

        assert kwargs["allow_redirects"] is False

        result = routes[url]

        if isinstance(result, Exception):
            raise result

        return result

    monkeypatch.setattr(
        "search_engine.crawler.requests.Session.get",
        fake_get
    )

    monkeypatch.setattr(
        "search_engine.crawler.time.sleep",
        lambda delay: delays.append(delay)
    )

    return routes, requested_urls, delays


def test_normalize_url():

    assert normalize_url(
        "https://EXAMPLE.test/about#team"
    ) == "https://example.test/about"

    assert normalize_url("mailto:test@example.test") is None


def test_extract_text():

    html = """
        <title>Example</title>
        <p>Visible content</p>
        <script>hidden_script</script>
        <style>hidden_style</style>
    """

    title, text = extract_text(html)

    assert title == "Example"
    assert "Visible content" in text
    assert "hidden_script" not in text
    assert "hidden_style" not in text


def test_crawl_permissions_and_duplicates(mock_website):

    routes, requested_urls, delays = mock_website

    documents = crawl(BASE_URL, max_pages=5)

    assert len(documents) == 2

    assert requested_urls == [
        f"{BASE_URL}/robots.txt",
        f"{BASE_URL}/",
        f"{BASE_URL}/a"
    ]

    assert delays == [1.0, 2, 2]


def test_maximum_pages(mock_website):

    documents = crawl(BASE_URL, max_pages=1)

    assert len(documents) == 1


def test_external_redirect(mock_website):

    routes, requested_urls, delays = mock_website

    routes[f"{BASE_URL}/"] = response(
        status=302,
        headers={
            "Location": "https://external.test/"
        }
    )

    assert crawl(BASE_URL, max_pages=5) == {}

    assert "https://external.test/" not in requested_urls


def test_robots_timeout(mock_website):

    routes, requested_urls, delays = mock_website

    routes[f"{BASE_URL}/robots.txt"] = requests.Timeout(
        "Connection timed out"
    )

    assert crawl(BASE_URL, max_pages=5) == {}

    assert requested_urls == [
        f"{BASE_URL}/robots.txt"
    ]


def test_page_fetch_failure(mock_website):

    routes, requested_urls, delays = mock_website

    routes[f"{BASE_URL}/a"] = requests.Timeout(
        "Connection timed out"
    )

    documents = crawl(BASE_URL, max_pages=5)

    assert len(documents) == 1


def test_non_html_page(mock_website):

    routes, requested_urls, delays = mock_website

    routes[f"{BASE_URL}/a"] = response(
        '{"message": "Example"}',
        headers={
            "Content-Type": "application/json"
        }
    )

    documents = crawl(BASE_URL, max_pages=5)

    assert len(documents) == 1