"""Score past predictions against actual BTC prices."""
from datetime import datetime, timezone, timedelta
from btc_analyzer.tracker.db import get_unchecked_predictions, insert_actual
from btc_analyzer.utils.http import fetch_json

WINDOWS = {
    "1h": timedelta(hours=1),
    "4h": timedelta(hours=4),
    "24h": timedelta(hours=24),
}


def get_current_btc_price() -> float | None:
    """Fetch current BTC price for scoring."""
    try:
        data = fetch_json(
            "https://api.coingecko.com/api/v3/simple/price",
            params={"ids": "bitcoin", "vs_currencies": "usd"},
        )
        return data["bitcoin"]["usd"]
    except Exception:
        return None


def score_predictions():
    """Check all unchecked predictions whose time window has elapsed."""
    current_price = get_current_btc_price()
    if current_price is None:
        print("BTC価格を取得できませんでした。スコアリングをスキップします。")
        return

    now = datetime.now(timezone.utc)
    scored = 0

    for window_name, delta in WINDOWS.items():
        unchecked = get_unchecked_predictions(window_name)
        for pred in unchecked:
            created = datetime.fromisoformat(pred["created_at"])
            if now - created < delta:
                continue  # Not enough time has passed

            pred_direction = pred.get(f"pred_{window_name}_direction", "NEUTRAL")
            pred_target = pred.get(f"pred_{window_name}_target")
            base_price = pred.get("btc_price_at_prediction")

            if base_price is None or base_price == 0:
                continue

            # Determine actual direction
            actual_direction = "UP" if current_price > base_price else ("DOWN" if current_price < base_price else "NEUTRAL")
            direction_correct = pred_direction == actual_direction

            # Calculate target error
            error_pct = 0.0
            if pred_target and pred_target > 0:
                error_pct = abs(current_price - pred_target) / pred_target * 100

            insert_actual(pred["id"], window_name, current_price, direction_correct, error_pct)
            scored += 1

            status = "的中" if direction_correct else "外れ"
            print(f"  [{window_name}] 予測ID {pred['id']}: {status} "
                  f"(予測={pred_direction}, 実際={actual_direction}, 誤差={error_pct:.2f}%)")

    if scored == 0:
        print("スコアリング対象の予測はありませんでした。")
    else:
        print(f"\n{scored}件の予測をスコアリングしました。")
