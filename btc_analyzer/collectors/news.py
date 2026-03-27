"""Collector for BTC news headlines from CryptoPanic."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json
from btc_analyzer import config


class NewsCollector(BaseCollector):
    name = "news"
    category = "sentiment"

    CRYPTOPANIC_URL = "https://cryptopanic.com/api/free/v1/posts/"

    def collect(self) -> dict:
        try:
            api_key = config.CRYPTOPANIC_API_KEY
            if not api_key:
                return self._skipped("CryptoPanic API key not configured")

            params = {
                "auth_token": api_key,
                "currencies": "BTC",
                "kind": "news",
                "public": "true",
            }
            resp = fetch_json(self.CRYPTOPANIC_URL, params=params)

            results = resp.get("results", [])[:10]
            items = []
            for item in results:
                source = item.get("source", {})
                items.append({
                    "title": item.get("title"),
                    "source": source.get("title") if isinstance(source, dict) else source,
                    "published_at": item.get("published_at"),
                    "url": item.get("url"),
                })

            return self._ok({"news_items": items})
        except Exception as e:
            return self._error(str(e))
