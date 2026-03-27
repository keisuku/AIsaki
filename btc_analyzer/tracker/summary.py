"""Generate accuracy summary for prompt injection."""
from btc_analyzer.tracker.db import get_accuracy_stats


def generate_accuracy_summary(days: int = 7) -> str:
    """Generate a text summary of prediction accuracy for the Claude prompt."""
    stats = get_accuracy_stats(days)

    if not stats:
        return ""

    lines = [f"過去{days}日間の予測精度:"]
    for window in ["1h", "4h", "24h"]:
        if window in stats:
            s = stats[window]
            lines.append(
                f"- {window}予測: 方向的中率 {s['accuracy_pct']}% "
                f"({s['correct']}/{s['total']}), "
                f"平均価格誤差 {s['avg_error_pct']}%"
            )

    total_correct = sum(s.get("correct", 0) for s in stats.values())
    total = sum(s.get("total", 0) for s in stats.values())
    if total > 0:
        lines.append(f"- 全体的中率: {total_correct}/{total} ({total_correct / total * 100:.1f}%)")

    return "\n".join(lines)


def print_accuracy_report(days: int = 7):
    """Print a formatted accuracy report to stdout."""
    stats = get_accuracy_stats(days)

    if not stats:
        print("まだスコアリングされた予測がありません。")
        print("'python -m btc_analyzer track' を実行して予測をスコアリングしてください。")
        return

    print(f"\n{'='*50}")
    print(f"  BTC予測精度レポート（過去{days}日間）")
    print(f"{'='*50}\n")

    for window in ["1h", "4h", "24h"]:
        if window in stats:
            s = stats[window]
            bar = "█" * int(s["accuracy_pct"] / 5) + "░" * (20 - int(s["accuracy_pct"] / 5))
            print(f"  {window:>3} 予測:")
            print(f"    的中率: [{bar}] {s['accuracy_pct']}% ({s['correct']}/{s['total']})")
            print(f"    平均誤差: {s['avg_error_pct']}%")
            print()

    total_correct = sum(s.get("correct", 0) for s in stats.values())
    total = sum(s.get("total", 0) for s in stats.values())
    if total > 0:
        overall = total_correct / total * 100
        print(f"  総合的中率: {overall:.1f}% ({total_correct}/{total})")
    print(f"{'='*50}\n")
