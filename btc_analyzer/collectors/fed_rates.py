"""Collector for Federal Reserve interest rate data via FRED API."""
from datetime import date
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json
from btc_analyzer import config


# 2026 FOMC meeting dates (approximate two-day meetings)
_FOMC_DATES_2026 = [
    (date(2026, 1, 28), date(2026, 1, 29)),
    (date(2026, 3, 18), date(2026, 3, 19)),
    (date(2026, 5, 6), date(2026, 5, 7)),
    (date(2026, 6, 17), date(2026, 6, 18)),
    (date(2026, 7, 29), date(2026, 7, 30)),
    (date(2026, 9, 16), date(2026, 9, 17)),
    (date(2026, 10, 28), date(2026, 10, 29)),
    (date(2026, 12, 9), date(2026, 12, 10)),
]


def _next_fomc(today: date | None = None) -> dict:
    """Return the next upcoming FOMC meeting relative to *today*."""
    today = today or date.today()
    for start, end in _FOMC_DATES_2026:
        if end >= today:
            return {
                "start": start.isoformat(),
                "end": end.isoformat(),
                "days_away": (start - today).days,
            }
    # All 2026 dates have passed; return the last one as reference
    start, end = _FOMC_DATES_2026[-1]
    return {
        "start": start.isoformat(),
        "end": end.isoformat(),
        "days_away": (start - today).days,
        "note": "All 2026 FOMC meetings have concluded",
    }


class FedRatesCollector(BaseCollector):
    name = "fed_rates"
    category = "macro"

    FRED_URL = "https://api.stlouisfed.org/fred/series/observations"

    def collect(self) -> dict:
        try:
            api_key = config.FRED_API_KEY
            if not api_key:
                return self._skipped("FRED API key not configured")

            params = {
                "series_id": "FEDFUNDS",
                "sort_order": "desc",
                "limit": 1,
                "api_key": api_key,
                "file_type": "json",
            }
            resp = fetch_json(self.FRED_URL, params=params)

            observations = resp.get("observations", [])
            current_rate = None
            observation_date = None
            if observations:
                current_rate = observations[0].get("value")
                observation_date = observations[0].get("date")

            next_fomc = _next_fomc()

            return self._ok({
                "current_rate": current_rate,
                "observation_date": observation_date,
                "next_fomc": next_fomc,
                "fomc_schedule_2026": [
                    {"start": s.isoformat(), "end": e.isoformat()}
                    for s, e in _FOMC_DATES_2026
                ],
            })
        except Exception as e:
            return self._error(str(e))
