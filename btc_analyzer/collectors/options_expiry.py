"""Collector for BTC options open interest from Deribit."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json


class OptionsExpiryCollector(BaseCollector):
    name = "options_expiry"
    category = "derivatives"

    DERIBIT_URL = "https://www.deribit.com/api/v2/public/get_book_summary_by_currency"

    def collect(self) -> dict:
        try:
            resp = fetch_json(self.DERIBIT_URL, params={
                "currency": "BTC",
                "kind": "option",
            })
            summaries = resp.get("result", [])

            total_oi_btc = 0.0
            for item in summaries:
                total_oi_btc += float(item.get("open_interest", 0))

            # Estimate USD value using mid_price or mark_price from the
            # underlying, or fall back to fetching BTC price from CoinGecko.
            btc_price = None
            try:
                if summaries:
                    btc_price = float(summaries[0].get("underlying_price", 0))
                if not btc_price:
                    price_resp = fetch_json(
                        "https://api.coingecko.com/api/v3/simple/price",
                        params={"ids": "bitcoin", "vs_currencies": "usd"},
                    )
                    btc_price = price_resp.get("bitcoin", {}).get("usd")
            except Exception:
                pass

            total_oi_usd = None
            if btc_price:
                total_oi_usd = round(total_oi_btc * btc_price, 2)

            return self._ok({
                "total_oi_btc": round(total_oi_btc, 4),
                "total_oi_usd": total_oi_usd,
            })
        except Exception as e:
            return self._error(str(e))
