"""Collector for the Crypto Fear & Greed Index from Alternative.me."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json


class FearGreedCollector(BaseCollector):
    name = "fear_greed"
    category = "sentiment"

    API_URL = "https://api.alternative.me/fng/"

    def collect(self) -> dict:
        try:
            resp = fetch_json(self.API_URL, params={"limit": "1"})
            entry = resp.get("data", [{}])[0]
            return self._ok({
                "value": int(entry.get("value", 0)),
                "value_classification": entry.get("value_classification", "Unknown"),
            })
        except Exception as e:
            return self._error(str(e))
