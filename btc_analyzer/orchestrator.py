"""Orchestrator: runs all collectors, feeds Claude, saves report."""
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from btc_analyzer.collectors import ALL_COLLECTORS, QUICK_COLLECTORS
from btc_analyzer.analysis.prompt_builder import SYSTEM_PROMPT, build_user_prompt
from btc_analyzer.analysis.claude_client import analyze
from btc_analyzer.analysis.report import save_report, extract_predictions
from btc_analyzer.tracker.db import insert_prediction
from btc_analyzer.tracker.summary import generate_accuracy_summary


def run_analysis(quick: bool = False) -> str:
    """Run full analysis pipeline. Returns path to saved report."""
    collector_classes = QUICK_COLLECTORS if quick else ALL_COLLECTORS

    # Step 1: Collect data in parallel
    print("データ収集中...")
    collected_data = _collect_all(collector_classes)

    ok_count = sum(1 for v in collected_data.values() if v.get("status") == "ok")
    total = len(collected_data)
    print(f"  {ok_count}/{total} コレクター成功\n")

    for name, result in collected_data.items():
        status = result.get("status", "unknown")
        icon = "✓" if status == "ok" else ("⊘" if status == "skipped" else "✗")
        err = f" ({result.get('error', '')})" if status != "ok" else ""
        print(f"  {icon} {name}{err}")

    # Step 2: Build prompt with accuracy feedback
    print("\nAI分析プロンプト構築中...")
    accuracy_summary = generate_accuracy_summary()
    user_prompt = build_user_prompt(collected_data, accuracy_summary)

    # Step 3: Send to Claude
    print("Claude APIで分析実行中...")
    analysis_text = analyze(SYSTEM_PROMPT, user_prompt)
    print("  分析完了\n")

    # Step 4: Save report
    report_path = save_report(analysis_text, collected_data)
    print(f"レポート保存: {report_path}\n")

    # Step 5: Extract and store predictions
    btc_data = collected_data.get("btc_price", {}).get("data", {})
    current_price = btc_data.get("price_usd", 0)
    if current_price:
        predictions = extract_predictions(analysis_text, current_price)
        pred_id = insert_prediction(predictions, str(report_path))
        print(f"予測をDB保存 (ID: {pred_id})")

    # Step 6: Print report to stdout
    print("\n" + "=" * 60)
    print(analysis_text)
    print("=" * 60)

    return str(report_path)


def _collect_all(collector_classes: list) -> dict:
    """Run all collectors in parallel using ThreadPoolExecutor."""
    results = {}
    collectors = [cls() for cls in collector_classes]

    with ThreadPoolExecutor(max_workers=8) as pool:
        future_to_name = {
            pool.submit(c.collect): c.name for c in collectors
        }
        for future in as_completed(future_to_name):
            name = future_to_name[future]
            try:
                results[name] = future.result()
            except Exception as e:
                results[name] = {
                    "status": "error",
                    "timestamp": "",
                    "data": {},
                    "error": str(e),
                }
    return results
