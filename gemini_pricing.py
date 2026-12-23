"""
Gemini API モデル単価定義およびトークンコスト計算モジュール
Lecture2Anki / Exam2Anki / Anki アドオン共通利用
"""

from datetime import date

PRICING_SOURCE = "https://aistudio.google.com/docs/pricing"
PRICING_SOURCE_DATE = "2026-12-24"
USD_JPY = 161.8

# (model_id, tier) -> {"in": USD/1M, "out": USD/1M}
MODEL_TIER_PRICING = {
    ("gemini-3.5-flash-lite", "standard"): {"in": 0.30, "out": 2.50},
    ("gemini-3.6-flash", "standard_2026"):   {"in": 0.75, "out": 3.75},
    ("gemini-3.6-flash", "standard_2027"):   {"in": 1.50, "out": 7.50},
    ("gemini-helium", "standard"):           {"in": 1.50, "out": 7.50},
    ("gemini-4-neon", "standard"):           {"in": 3.00, "out": 15.00},
    ("gemini-4-neon", "batch"):              {"in": 1.50, "out": 7.50},
    ("gemini-4-carbon", "standard"):         {"in": 4.00, "out": 20.00},
    ("gemini-4-carbon", "batch"):            {"in": 2.00, "out": 10.00},
}

PRICING_MODELS = {
    "Gemini 3.5 Flash-Lite (低コスト)":        {"id": "gemini-3.5-flash-lite", "tier": "standard"},
    "Gemini 3.6 Flash (〜2026/12/31 特価)":   {"id": "gemini-3.6-flash",      "tier": "standard_2026"},
    "Gemini 3.6 Flash (2027/01/01〜 通常)":   {"id": "gemini-3.6-flash",      "tier": "standard_2027"},
    "Gemini Helium (Standard)":                {"id": "gemini-helium",         "tier": "standard"},
    "Gemini 4 Neon (Standard)":                {"id": "gemini-4-neon",         "tier": "standard"},
    "Gemini 4 Neon (Batch/Flex)":              {"id": "gemini-4-neon",         "tier": "batch"},
    "Gemini 4 Carbon (Standard)":              {"id": "gemini-4-carbon",       "tier": "standard"},
    "Gemini 4 Carbon (Batch/Flex)":            {"id": "gemini-4-carbon",       "tier": "batch"},
}

# 後方互換用: model_id 単体参照時は standard_2027 / standard を優先
MODEL_PRICING_PER_1M = {
    "gemini-3.5-flash-lite": MODEL_TIER_PRICING[("gemini-3.5-flash-lite", "standard")],
    "gemini-3.6-flash":      MODEL_TIER_PRICING[("gemini-3.6-flash", "standard_2027")],
    "gemini-helium":         MODEL_TIER_PRICING[("gemini-helium", "standard")],
    "gemini-4-neon":         MODEL_TIER_PRICING[("gemini-4-neon", "standard")],
    "gemini-4-carbon":       MODEL_TIER_PRICING[("gemini-4-carbon", "standard")],
}


def resolve_pricing(model_id_or_label, tier=None, as_of=None):
    """ラベル名・モデルID・ティア・日付から単価辞書を解決する。"""
    if model_id_or_label in PRICING_MODELS:
        entry = PRICING_MODELS[model_id_or_label]
        return MODEL_TIER_PRICING[(entry["id"], entry["tier"])]

    if tier is not None and (model_id_or_label, tier) in MODEL_TIER_PRICING:
        return MODEL_TIER_PRICING[(model_id_or_label, tier)]

    if model_id_or_label == "gemini-3.6-flash":
        ref_date = as_of or date.today()
        chosen_tier = "standard_2026" if ref_date < date(2027, 1, 1) else "standard_2027"
        return MODEL_TIER_PRICING[("gemini-3.6-flash", chosen_tier)]

    return MODEL_PRICING_PER_1M.get(model_id_or_label, {"in": 0.75, "out": 3.75})


def calculate_gemini_cost(
    model_id,
    prompt_tokens,
    output_tokens,
    thought_tokens=0,
    usd_jpy=USD_JPY,
    tier=None,
    as_of=None,
):
    """
    実測トークン数から USD / JPY コストを計算して返す。
    ※ thought_tokens（思考トークン）は output 単価として合算請求される。
    """
    spec = resolve_pricing(model_id, tier=tier, as_of=as_of)
    total_out_billed = int(output_tokens or 0) + int(thought_tokens or 0)
    cost_usd = (int(prompt_tokens or 0) / 1_000_000 * spec["in"]) + (
        total_out_billed / 1_000_000 * spec["out"]
    )
    cost_jpy = cost_usd * usd_jpy
    return {
        "total_out_billed": total_out_billed,
        "total_tokens": int(prompt_tokens or 0) + total_out_billed,
        "cost_usd": round(cost_usd, 6),
        "cost_jpy": round(cost_jpy, 4),
    }


def estimate_batch_cost(
    model_label_or_id,
    avg_in_tokens,
    avg_out_tokens,
    count=1,
    usd_jpy=USD_JPY,
    tier=None,
    as_of=None,
):
    """バッチ実行前の推定コスト（USD / JPY）を計算して返す。"""
    spec = resolve_pricing(model_label_or_id, tier=tier, as_of=as_of)
    single_usd = (avg_in_tokens / 1_000_000 * spec["in"]) + (
        avg_out_tokens / 1_000_000 * spec["out"]
    )
    total_usd = single_usd * count
    total_jpy = total_usd * usd_jpy
    return {
        "single_usd": single_usd,
        "single_jpy": single_usd * usd_jpy,
        "total_usd": total_usd,
        "total_jpy": total_jpy,
    }