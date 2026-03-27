"""Collector for WTI and Brent crude oil prices via Yahoo Finance API."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json


class OilPricesCollector(BaseCollector):
    name = "oil_prices"
    category = "macro"

    def collect(self) -> dict:
        try:
            wti_price = self._get_yahoo_price("CL=F")
            brent_price = self._get_yahoo_price("BZ=F")

            if wti_price is None and brent_price is None:
                return self._error("Could not fetch any oil price data")

            return self._ok({
                "wti_price": round(wti_price, 2) if wti_price else None,
                "brent_price": round(brent_price, 2) if brent_price else None,
            })
        except Exception as e:
            return self._error(str(e))

    def _get_yahoo_price(self, symbol: str) -> float | None:
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            params = {"interval": "1d", "range": "1d"}
            data = fetch_json(url, params=params)
            result = data.get("chart", {}).get("result", [])
            if not result:
                return None
            meta = result[0].get("meta", {})
            return meta.get("regularMarketPrice")
        except Exception:
            return None
