"""CLI entry point for BTC Analyzer."""
import argparse
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        prog="btc_analyzer",
        description="BTC先物 AIファンダメンタル・アナリスト",
    )
    subparsers = parser.add_subparsers(dest="command", help="コマンド")

    # run
    run_parser = subparsers.add_parser("run", help="フル分析実行")
    run_parser.add_argument("--quick", action="store_true", help="高速モード（スクレイピング省略）")

    # track
    subparsers.add_parser("track", help="過去予測の精度チェック")

    # accuracy
    acc_parser = subparsers.add_parser("accuracy", help="精度サマリー表示")
    acc_parser.add_argument("--days", type=int, default=7, help="集計日数（デフォルト: 7）")

    # list
    list_parser = subparsers.add_parser("list", help="過去レポート一覧")
    list_parser.add_argument("--limit", type=int, default=20, help="表示件数")

    # show
    show_parser = subparsers.add_parser("show", help="レポート表示")
    show_parser.add_argument("id", type=int, help="予測ID")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    if args.command == "run":
        from btc_analyzer.orchestrator import run_analysis
        run_analysis(quick=args.quick)

    elif args.command == "track":
        from btc_analyzer.tracker.scorer import score_predictions
        print("予測スコアリング実行中...")
        score_predictions()

    elif args.command == "accuracy":
        from btc_analyzer.tracker.summary import print_accuracy_report
        print_accuracy_report(days=args.days)

    elif args.command == "list":
        from btc_analyzer.tracker.db import get_all_predictions
        predictions = get_all_predictions(limit=args.limit)
        if not predictions:
            print("まだ予測がありません。'python -m btc_analyzer run' を実行してください。")
            return
        print(f"\n{'ID':>4} | {'日時':^20} | {'BTC価格':>10} | {'方向(1h)':>8} | {'確信度':>6} | レポート")
        print("-" * 90)
        for p in predictions:
            dt = p["created_at"][:19].replace("T", " ")
            price = f"${p['btc_price_at_prediction']:,.0f}" if p["btc_price_at_prediction"] else "N/A"
            d1h = p.get("pred_1h_direction", "N/A")
            conf = f"{p.get('confidence', 0):.1f}/10" if p.get("confidence") else "N/A"
            rpath = Path(p.get("report_path", "")).name if p.get("report_path") else "N/A"
            print(f"{p['id']:>4} | {dt:^20} | {price:>10} | {d1h:>8} | {conf:>6} | {rpath}")

    elif args.command == "show":
        from btc_analyzer.tracker.db import get_all_predictions
        predictions = get_all_predictions(limit=100)
        pred = next((p for p in predictions if p["id"] == args.id), None)
        if not pred:
            print(f"予測ID {args.id} が見つかりません。")
            return
        report_path = pred.get("report_path")
        if report_path and Path(report_path).exists():
            print(Path(report_path).read_text(encoding="utf-8"))
        else:
            print(f"レポートファイルが見つかりません: {report_path}")


if __name__ == "__main__":
    main()
