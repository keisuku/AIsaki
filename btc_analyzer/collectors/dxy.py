"""Collector for US Dollar Index (DXY) via free API."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json


class DxyCollector(BaseCollector):
    name = "dxy"
    category = "macro"

    def collect(self) -> dict:
        try:
            # Use exchangerate or fallback approach
            # Try Yahoo Finance chart API (public, no library needed)
            url = "https://query1.finance.yahoo.com/v8/finance/chart/DX-Y.NYB"
            params = {"interval": "1d", "range": "5d"}
            data = fetch_json(url, params=params)

            result = data.get("chart", {}).get("result", [])
            if not result:
                return self._error("No DXY data from Yahoo Finance API")

            closes = result[0].get("indicators", {}).get("quote", [{}])[0].get("close", [])
            closes = [c for c in closes if c is not None]

            if len(closes) < 2:
                return self._error("Insufficient DXY close data")

            last_close = closes[-1]
            prev_close = closes[-2]
            change_pct = ((last_close - prev_close) / prev_close) * 100

            return self._ok({
                "value": round(last_close, 3),
                "change_pct": round(change_pct, 4),
            })
        except Exception as e:
            return self._error(str(e))
