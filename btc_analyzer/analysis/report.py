"""Report generation and storage."""
import re
from datetime import datetime, timezone
from pathlib import Path
from btc_analyzer.config import REPORTS_DIR
from btc_analyzer.utils.formatting import now_jst, fmt_jst


def save_report(analysis_text: str, collected_data: dict) -> Path:
    """Save the analysis report as a markdown file. Returns the file path."""
    ts = now_jst()
    filename = ts.strftime("%Y%m%d_%H%M%S") + ".md"
    filepath = REPORTS_DIR / filename

    btc_data = collected_data.get("btc_price", {}).get("data", {})
    price = btc_data.get("price_usd", "N/A")
    price_str = f"${price:,.0f}" if isinstance(price, (int, float)) else str(price)

    header = f"""# BTC ファンダメンタル分析レポート
**生成日時:** {fmt_jst(ts)} | **BTC価格:** {price_str}

---

"""
    filepath.write_text(header + analysis_text, encoding="utf-8")
    return filepath


def extract_predictions(analysis_text: str, current_price: float) -> dict:
    """Extract structured predictions from the analysis text for tracking."""
    predictions = {
        "btc_price_at_prediction": current_price,
        "pred_1h_direction": _extract_direction(analysis_text, "1時間後"),
        "pred_1h_target": _extract_price(analysis_text, "1時間後"),
        "pred_4h_direction": _extract_direction(analysis_text, "4時間後"),
        "pred_4h_target": _extract_price(analysis_text, "4時間後"),
        "pred_24h_direction": _extract_direction(analysis_text, "24時間後"),
        "pred_24h_target": _extract_price(analysis_text, "24時間後"),
        "bull_target": _extract_scenario_price(analysis_text, "ブル"),
        "bear_target": _extract_scenario_price(analysis_text, "ベア"),
    }
    # Extract overall confidence (average of available)
    confidences = []
    for window in ["1時間後", "4時間後", "24時間後"]:
        c = _extract_confidence(analysis_text, window)
        if c is not None:
            confidences.append(c)
    predictions["confidence"] = sum(confidences) / len(confidences) if confidences else 5.0

    return predictions


def _extract_direction(text: str, window: str) -> str:
    """Extract direction (UP/DOWN/NEUTRAL) near a time window label."""
    # Look for the section
    pattern = rf"{window}.*?方向:\s*(UP|DOWN|NEUTRAL|▲UP|▼DOWN|◆NEUTRAL)"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match:
        d = match.group(1).upper().replace("▲", "").replace("▼", "").replace("◆", "")
        return d
    return "NEUTRAL"


def _extract_price(text: str, window: str) -> float | None:
    """Extract predicted price near a time window label."""
    idx = text.find(window)
    if idx == -1:
        return None
    section = text[idx:idx + 500]
    # Look for "予測価格: $XX,XXX" pattern
    match = re.search(r"予測価格[：:]\s*\$?([\d,]+)", section)
    if match:
        return float(match.group(1).replace(",", ""))
    return None


def _extract_scenario_price(text: str, scenario: str) -> float | None:
    """Extract price target from bull/bear scenario."""
    pattern = rf"{scenario}.*?価格目標[：:]\s*\$?([\d,]+)"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return float(match.group(1).replace(",", ""))
    return None


def _extract_confidence(text: str, window: str) -> float | None:
    """Extract confidence score near a time window."""
    idx = text.find(window)
    if idx == -1:
        return None
    section = text[idx:idx + 500]
    match = re.search(r"確信度[：:]\s*(\d+)\s*/\s*10", section)
    if match:
        return float(match.group(1))
    return None
