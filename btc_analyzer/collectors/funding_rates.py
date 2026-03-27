"""Collector for BTC perpetual funding rates from Binance and Bybit."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json


class FundingRatesCollector(BaseCollector):
    name = "funding_rates"
    category = "derivatives"

    BINANCE_URL = "https://fapi.binance.com/fapi/v1/fundingRate"
    BYBIT_URL = "https://api.bybit.com/v5/market/tickers"

    def collect(self) -> dict:
        try:
            binance_rate = None
            bybit_rate = None

            # Binance funding rate
            try:
                resp = fetch_json(self.BINANCE_URL, params={
                    "symbol": "BTCUSDT",
                    "limit": "1",
                })
                if resp and len(resp) > 0:
                    binance_rate = float(resp[0].get("fundingRate", 0)) * 100
            except Exception:
                pass

            # Bybit funding rate
            try:
                resp = fetch_json(self.BYBIT_URL, params={
                    "category": "linear",
                    "symbol": "BTCUSDT",
                })
                tickers = resp.get("result", {}).get("list", [])
                if tickers:
                    bybit_rate = float(tickers[0].get("fundingRate", 0)) * 100
            except Exception:
                pass

            return self._ok({
                "binance_rate": binance_rate,
                "bybit_rate": bybit_rate,
            })
        except Exception as e:
            return self._error(str(e))
