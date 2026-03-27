"""Collector for Bitcoin ETF flow data from CoinGlass."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json


class EtfFlowsCollector(BaseCollector):
    name = "etf_flows"
    category = "market"

    COINGLASS_URL = "https://api.coinglass.com/api/bitcoin-etf/list"

    def collect(self) -> dict:
        try:
            headers = {
                "Accept": "application/json",
                "Referer": "https://www.coinglass.com",
            }
            resp = fetch_json(self.COINGLASS_URL, headers=headers)

            data = resp.get("data", resp)
            if not data:
                return self._error(
                    "ETF flow data unavailable - manual check required"
                )

            # Extract individual fund flows if the response is a list
            fund_flows = []
            total_net_flow = 0.0

            if isinstance(data, list):
                for fund in data:
                    flow = fund.get("netFlow", fund.get("net_flow", 0)) or 0
                    fund_flows.append({
                        "name": fund.get("name", fund.get("symbol", "unknown")),
                        "net_flow": flow,
                    })
                    total_net_flow += float(flow)
            elif isinstance(data, dict):
                total_net_flow = float(
                    data.get("totalNetFlow", data.get("total_net_flow", 0)) or 0
                )
                for fund in data.get("list", data.get("funds", [])):
                    flow = fund.get("netFlow", fund.get("net_flow", 0)) or 0
                    fund_flows.append({
                        "name": fund.get("name", fund.get("symbol", "unknown")),
                        "net_flow": flow,
                    })

            return self._ok({
                "total_net_flow": total_net_flow,
                "fund_flows": fund_flows,
            })
        except Exception:
            return self._error(
                "ETF flow data unavailable - manual check required"
            )
