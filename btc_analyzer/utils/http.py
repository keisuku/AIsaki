"""Shared HTTP client with retries and timeout."""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from btc_analyzer.config import HTTP_TIMEOUT, HTTP_RETRIES, USER_AGENT


def get_session() -> requests.Session:
    """Create a requests session with retry logic."""
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    retry = Retry(
        total=HTTP_RETRIES,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_json(url: str, params: dict | None = None, headers: dict | None = None) -> dict:
    """Fetch JSON from URL with error handling."""
    session = get_session()
    if headers:
        session.headers.update(headers)
    resp = session.get(url, params=params, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def fetch_html(url: str, params: dict | None = None) -> str:
    """Fetch HTML content from URL."""
    session = get_session()
    resp = session.get(url, params=params, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    return resp.text
