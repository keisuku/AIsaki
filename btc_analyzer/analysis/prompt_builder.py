"""Build structured prompts for Claude analysis from collected data."""
from btc_analyzer.utils.formatting import now_jst, fmt_jst


SYSTEM_PROMPT = """あなたはBTC先物専門のファンダメンタル・アナリストAIです。
世界最高レベルの分析を、提供されたデータに基づいて実行してください。

重要なルール:
- 全ての数値は具体的に記載すること（「上昇傾向」ではなく「+2.3%」など）
- 推測と事実を明確に区別すること
- データが欠損している場合は「データ取得不可」と明記し、利用可能な情報で最善の分析を行うこと
- 出力は全て日本語で行うこと
- 時刻は全てJST（日本標準時）で表記すること"""


def build_user_prompt(collected_data: dict, accuracy_summary: str = "") -> str:
    """Build the user prompt from all collected data."""
    sections = []
    timestamp = fmt_jst(now_jst())

    sections.append(f"# BTC先物 ファンダメンタル分析リクエスト\n分析時刻: {timestamp}\n")

    # Market data
    sections.append(_format_market_data(collected_data))
    sections.append(_format_derivatives_data(collected_data))
    sections.append(_format_macro_data(collected_data))
    sections.append(_format_sentiment_data(collected_data))
    sections.append(_format_onchain_data(collected_data))
    sections.append(_format_news_data(collected_data))
    sections.append(_format_regulatory_data(collected_data))
    sections.append(_format_geopolitics_data(collected_data))

    if accuracy_summary:
        sections.append(f"## 過去の予測精度（自己改善用）\n{accuracy_summary}\n")

    sections.append(_format_output_instructions())

    return "\n".join(sections)


def _extract(collected_data: dict, key: str) -> dict:
    """Safely extract collector data."""
    entry = collected_data.get(key, {})
    if entry.get("status") == "ok":
        return entry.get("data", {})
    return {}


def _format_market_data(data: dict) -> str:
    btc = _extract(data, "btc_price")
    lines = ["## 現在の市場データ"]
    if btc:
        lines.append(f"- BTC価格: ${btc.get('price_usd', 'N/A'):,.0f}" if isinstance(btc.get('price_usd'), (int, float)) else f"- BTC価格: {btc.get('price_usd', 'N/A')}")
        lines.append(f"- 24h変動: {btc.get('change_24h_pct', 'N/A')}%")
        lines.append(f"- 24h出来高: ${btc.get('volume_24h', 'N/A'):,.0f}" if isinstance(btc.get('volume_24h'), (int, float)) else f"- 24h出来高: {btc.get('volume_24h', 'N/A')}")
        lines.append(f"- 時価総額: ${btc.get('market_cap', 'N/A'):,.0f}" if isinstance(btc.get('market_cap'), (int, float)) else f"- 時価総額: {btc.get('market_cap', 'N/A')}")
    else:
        lines.append("- BTC価格: データ取得不可")

    etf = _extract(data, "etf_flows")
    if etf:
        lines.append(f"- ETFフロー: {etf}")
    else:
        lines.append("- ETFフロー: データ取得不可")

    return "\n".join(lines) + "\n"


def _format_derivatives_data(data: dict) -> str:
    lines = ["## デリバティブデータ"]

    fr = _extract(data, "funding_rates")
    if fr:
        if fr.get("binance_rate") is not None:
            lines.append(f"- Binanceファンディングレート: {fr['binance_rate']}%")
        if fr.get("bybit_rate") is not None:
            lines.append(f"- Bybitファンディングレート: {fr['bybit_rate']}%")
    else:
        lines.append("- ファンディングレート: データ取得不可")

    opt = _extract(data, "options_expiry")
    if opt:
        lines.append(f"- オプション建玉合計(BTC): {opt.get('total_oi_btc', 'N/A')}")
        if opt.get("total_oi_usd"):
            lines.append(f"- オプション建玉合計(USD): ${opt['total_oi_usd']:,.0f}" if isinstance(opt.get('total_oi_usd'), (int, float)) else f"- オプション建玉合計(USD): {opt['total_oi_usd']}")
    else:
        lines.append("- オプションデータ: データ取得不可")

    return "\n".join(lines) + "\n"


def _format_macro_data(data: dict) -> str:
    lines = ["## マクロ経済データ"]

    fed = _extract(data, "fed_rates")
    if fed:
        lines.append(f"- Fed金利: {fed.get('current_rate', 'N/A')}%")
        lines.append(f"- 次回FOMC: {fed.get('next_fomc_date', 'N/A')}")
    else:
        lines.append("- Fed金利: データ取得不可")

    dxy = _extract(data, "dxy")
    if dxy:
        lines.append(f"- DXY(ドル指数): {dxy.get('value', 'N/A')}")
        if dxy.get("change_pct") is not None:
            lines.append(f"- DXY変動: {dxy['change_pct']}%")
    else:
        lines.append("- DXY: データ取得不可")

    oil = _extract(data, "oil_prices")
    if oil:
        if oil.get("wti_price"):
            lines.append(f"- WTI原油: ${oil['wti_price']}")
        if oil.get("brent_price"):
            lines.append(f"- Brent原油: ${oil['brent_price']}")
    else:
        lines.append("- 原油価格: データ取得不可")

    econ = _extract(data, "econ_calendar")
    if econ:
        events = econ.get("events", [])
        if events:
            lines.append("- 今週の経済イベント:")
            for ev in events[:5]:
                lines.append(f"  - {ev.get('title', 'N/A')} ({ev.get('date', '')})")
    else:
        lines.append("- 経済カレンダー: データ取得不可")

    return "\n".join(lines) + "\n"


def _format_sentiment_data(data: dict) -> str:
    lines = ["## 市場センチメント"]

    fg = _extract(data, "fear_greed")
    if fg:
        lines.append(f"- Fear & Greed Index: {fg.get('value', 'N/A')}/100 ({fg.get('value_classification', '')})")
    else:
        lines.append("- Fear & Greed: データ取得不可")

    return "\n".join(lines) + "\n"


def _format_onchain_data(data: dict) -> str:
    lines = ["## オンチェーンデータ"]

    whale = _extract(data, "whale_txns")
    if whale:
        lines.append(f"- 大口取引数（直近）: {whale.get('count', 'N/A')}件")
        txns = whale.get("transactions", [])
        if txns:
            lines.append("- 大口取引詳細:")
            for tx in txns[:5]:
                lines.append(f"  - {tx.get('amount_btc', 'N/A')} BTC")
    else:
        lines.append("- クジラ取引: データ取得不可")

    return "\n".join(lines) + "\n"


def _format_news_data(data: dict) -> str:
    lines = ["## 直近のBTCニュース"]

    news = _extract(data, "news")
    if news:
        items = news.get("items", [])
        if items:
            for item in items[:10]:
                src = item.get("source", "")
                lines.append(f"- [{item.get('title', 'N/A')}] (出典: {src})")
        else:
            lines.append("- ニュースなし")
    else:
        lines.append("- ニュースデータ: データ取得不可")

    return "\n".join(lines) + "\n"


def _format_regulatory_data(data: dict) -> str:
    lines = ["## 規制・政策ニュース"]

    reg = _extract(data, "regulatory")
    if reg:
        items = reg.get("headlines", [])
        if items:
            for item in items[:5]:
                lines.append(f"- {item.get('title', 'N/A')} (出典: {item.get('source', '')})")
        else:
            lines.append("- 規制関連ニュースなし")
    else:
        lines.append("- 規制データ: データ取得不可")

    return "\n".join(lines) + "\n"


def _format_geopolitics_data(data: dict) -> str:
    lines = ["## 地政学ニュース"]

    geo = _extract(data, "geopolitics")
    if geo:
        items = geo.get("headlines", [])
        if items:
            for item in items[:5]:
                lines.append(f"- {item.get('title', 'N/A')} (出典: {item.get('source', '')})")
        else:
            lines.append("- 地政学ニュースなし")
    else:
        lines.append("- 地政学データ: データ取得不可")

    return "\n".join(lines) + "\n"


def _format_output_instructions() -> str:
    return """
━━━━━━━━━━━━━━━━━━━━━━━━━━━
以下のフォーマットで分析結果を出力してください。
━━━━━━━━━━━━━━━━━━━━━━━━━━━

## STEP 1: イベントタイムライン（今後72時間・JST）

以下の形式で出力:
[時刻] [イベント名]
→ BTC影響: [ブル/ベア/中立] | 影響度: [1-5]
→ シナリオ: [もし○○なら→BTC$XX,XXX方向]
→ アクション: [リスクオン/リスクオフ/様子見]

## STEP 2: 5カテゴリ ファンダメンタル分析

各カテゴリを以下の形式で分析:

【1. 地政学リスク】スコア: [−5〜+5]
- 現状: [1-2文で要約]
- BTCへの影響経路: [原油→インフレ→Fed→BTCなど]
- 今後のカタリスト: [日時と内容]
- 判定: [リスクオン/リスクオフ]

【2. マクロ経済・金融政策】スコア: [−5〜+5]
- Fed金利、インフレ指標、市場の利下げ/利上げ期待
- 判定: [リスクオン/リスクオフ]

【3. オンチェーン・デリバティブ】スコア: [−5〜+5]
- ファンディングレート、OI、オプション満期、クジラ動向、ETFフロー
- 判定: [リスクオン/リスクオフ]

【4. 市場センチメント】スコア: [−5〜+5]
- Fear & Greed Index、清算データ
- 判定: [リスクオン/リスクオフ]

【5. 規制・政策】スコア: [−5〜+5]
- 直近の規制ニュース、SEC/CFTC動向
- 判定: [リスクオン/リスクオフ]

## STEP 3: 総合判断＆価格予測

### 総合スコア: [数値] / 10
（0=全面リスクオフ、5=中立、10=全面リスクオン）

### 1時間後予測
- 方向: [UP / DOWN / NEUTRAL]
- 予測価格: $XX,XXX
- 予測レンジ: $XX,XXX 〜 $XX,XXX
- 確信度: [X]/10
- 根拠（3点以内）

### 4時間後予測
[同形式]

### 24時間後予測
[同形式]

### ブルシナリオ（最高値予測）
- 条件: [具体的に何が起きたら]
- 価格目標: $XX,XXX
- 確率: [X]%

### ベアシナリオ（最安値予測）
- 条件: [具体的に何が起きたら]
- 価格目標: $XX,XXX
- 確率: [X]%

### 推奨アクション
[エントリー / 様子見 / 決済 / ポジション縮小]
- 理由: [1-2文]
- 条件付きエントリー: [もし$XX,XXXを超えたら/割ったら]
- 損切りライン: $XX,XXX
- 利確ターゲット: $XX,XXX

## STEP 4: リスクアラート

今後24時間の最大リスク要因TOP3:

1. [イベント名]（[時刻]）
   → 影響: [具体的にBTCがどう動くか]
   → 対策: [何をすべきか]

2. [同形式]
3. [同形式]
"""
