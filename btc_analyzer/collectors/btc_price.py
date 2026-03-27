"""Collector for current BTC price data from CoinGecko."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json


class BtcPriceCollector(BaseCollector):
    name = "btc_price"
    category = "market"

    COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"

    def collect(self) -> dict:
        try:
            params = {
                "ids": "bitcoin",
                "vs_currencies": "usd",
                "include_24hr_change": "true",
                "include_24hr_vol": "true",
                "include_market_cap": "true",
            }
            resp = fetch_json(self.COINGECKO_URL, params=params)
            btc = resp.get("bitcoin", {})
            return self._ok({
                "price_usd": btc.get("usd"),
                "change_24h_pct": btc.get("usd_24h_change"),
                "volume_24h": btc.get("usd_24h_vol"),
                "market_cap": btc.get("usd_market_cap"),
            })
        except Exception as e:
            return self._error(str(e))
