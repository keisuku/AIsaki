"""Collector for large BTC whale transactions from Blockchair."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json


class WhaleTxnsCollector(BaseCollector):
    name = "whale_txns"
    category = "on_chain"

    BLOCKCHAIR_URL = "https://api.blockchair.com/bitcoin/transactions"

    def collect(self) -> dict:
        try:
            params = {
                "q": "output_total(10000000000..)",
                "s": "time(desc)",
                "limit": "10",
            }
            resp = fetch_json(self.BLOCKCHAIR_URL, params=params)
            txns = resp.get("data", [])

            amounts_btc = []
            for tx in txns:
                satoshis = tx.get("output_total", 0)
                amounts_btc.append(round(satoshis / 1e8, 8))

            return self._ok({
                "count": len(txns),
                "amounts_btc": amounts_btc,
            })
        except Exception as e:
            return self._error(str(e))
