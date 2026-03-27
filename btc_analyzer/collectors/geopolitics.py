"""Collector for geopolitical news headlines via NewsAPI."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json
from btc_analyzer import config


class GeopoliticsCollector(BaseCollector):
    name = "geopolitics"
    category = "geopolitics"

    NEWSAPI_URL = "https://newsapi.org/v2/everything"

    def collect(self) -> dict:
        try:
            api_key = config.NEWSAPI_KEY
            if not api_key:
                return self._skipped("NewsAPI key not configured")

            params = {
                "q": '(geopolitical OR "middle east" OR sanctions OR war OR tariff)',
                "language": "en",
                "sortBy": "publishedAt",
                "pageSize": 10,
                "apiKey": api_key,
            }
            resp = fetch_json(self.NEWSAPI_URL, params=params)

            articles = resp.get("articles", [])
            headlines = []
            for article in articles:
                source = article.get("source", {})
                headlines.append({
                    "title": article.get("title"),
                    "source": source.get("name") if isinstance(source, dict) else source,
                    "publishedAt": article.get("publishedAt"),
                })

            return self._ok({"headlines": headlines})
        except Exception as e:
            return self._error(str(e))
