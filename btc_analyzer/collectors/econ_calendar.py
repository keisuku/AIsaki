"""Collector for upcoming US economic calendar events."""
from btc_analyzer.collectors.base import BaseCollector
from btc_analyzer.utils.http import fetch_json
from btc_analyzer import config


# Typical recurring US economic events by week-of-month pattern
_DEFAULT_EVENTS = [
    {"title": "ISM Manufacturing PMI", "importance": "high",
     "note": "First business day of each month"},
    {"title": "JOLTS Job Openings", "importance": "medium",
     "note": "Usually first week of month (two-month lag)"},
    {"title": "ADP Employment Report", "importance": "medium",
     "note": "Usually first Wednesday of month"},
    {"title": "Non-Farm Payrolls (NFP)", "importance": "high",
     "note": "First Friday of each month"},
    {"title": "CPI (Consumer Price Index)", "importance": "high",
     "note": "Usually second week of month"},
    {"title": "PPI (Producer Price Index)", "importance": "medium",
     "note": "Usually one day after CPI"},
    {"title": "Retail Sales", "importance": "high",
     "note": "Usually mid-month"},
    {"title": "FOMC Minutes / Rate Decision", "importance": "high",
     "note": "Approx every 6 weeks"},
    {"title": "GDP (Advance/Preliminary/Final)", "importance": "high",
     "note": "Last week of month (quarterly)"},
    {"title": "PCE Price Index", "importance": "high",
     "note": "Last Friday of month"},
]


class EconCalendarCollector(BaseCollector):
    name = "econ_calendar"
    category = "macro"

    NEWSAPI_URL = "https://newsapi.org/v2/everything"

    def collect(self) -> dict:
        try:
            api_key = config.NEWSAPI_KEY
            if not api_key:
                # Fallback to hardcoded typical calendar patterns
                return self._ok({
                    "source": "hardcoded_patterns",
                    "events": _DEFAULT_EVENTS,
                })

            params = {
                "q": "economic calendar US this week",
                "language": "en",
                "sortBy": "publishedAt",
                "pageSize": 5,
                "apiKey": api_key,
            }
            resp = fetch_json(self.NEWSAPI_URL, params=params)

            articles = resp.get("articles", [])
            events = []
            for article in articles:
                events.append({
                    "title": article.get("title"),
                    "date": article.get("publishedAt"),
                    "importance": "medium",
                })

            return self._ok({
                "source": "newsapi",
                "events": events,
            })
        except Exception as e:
            return self._error(str(e))
