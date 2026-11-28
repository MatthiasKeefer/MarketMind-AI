
import numpy as np
import pandas as pd

from config import SCORING_WEIGHTS


def analyze_market(
    df,
    fee_percent=0.0,
    target_growth_percent=10.0,
    min_orders=5
):
    required = {
        "item", "buy_price", "sell_price", "orders"
    }

    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    data = df.copy()

    for col in ["buy_price", "sell_price", "orders"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    data["orders"] = data["orders"].fillna(0)

    data = data[
        (data["buy_price"] > 0)
        & (data["sell_price"] > 0)
        & (data["orders"] >= min_orders)
    ].copy()

    if data.empty:
        return data

    fee = fee_percent / 100
    growth = target_growth_percent / 100

    # Immediate buy-and-sell calculation
    data["immediate_profit"] = (
        data["sell_price"] * (1 - fee)
        - data["buy_price"] * (1 + fee)
    )

    data["immediate_roi"] = (
        data["immediate_profit"] / data["buy_price"] * 100
    )

    # Hypothetical future selling scenario
    data["target_price"] = data["buy_price"] * (1 + growth)

    data["scenario_profit"] = (
        data["target_price"] * (1 - fee)
        - data["buy_price"] * (1 + fee)
    )

    data["scenario_roi"] = (
        data["scenario_profit"] / data["buy_price"] * 100
    )

    # Liquidity score
    max_orders = max(float(data["orders"].max()), 1)

    data["liquidity_score"] = (
        np.log1p(data["orders"])
        / np.log1p(max_orders)
    ) * 100

    # Spread quality
    data["spread_percent"] = (
        (data["buy_price"] - data["sell_price"])
        / data["buy_price"] * 100
    )

    data["profit_score"] = (
        data["immediate_roi"].clip(-100, 100) + 100
    ) / 2

    data["demand_score"] = data["liquidity_score"]

    data["trend_score"] = 50.0
    data["data_quality_score"] = 75.0

    data["opportunity_score"] = (
        data["profit_score"] * SCORING_WEIGHTS["profit"]
        + data["liquidity_score"] * SCORING_WEIGHTS["liquidity"]
        + data["demand_score"] * SCORING_WEIGHTS["demand"]
        + data["trend_score"] * SCORING_WEIGHTS["trend"]
        + data["data_quality_score"] * SCORING_WEIGHTS["data_quality"]
    ).clip(0, 100)

    data["recommendation"] = np.select(
        [
            data["immediate_profit"] > 0,
            data["opportunity_score"] >= 75,
            data["opportunity_score"] >= 55
        ],
        [
            "ARBITRAGE",
            "BUY WATCHLIST",
            "OBSERVE"
        ],
        default="HIGH RISK"
    )

    return data.sort_values(
        "opportunity_score",
        ascending=False
    ).reset_index(drop=True)


def best_item(df, **kwargs):
    result = analyze_market(df, **kwargs)

    if result.empty:
        return None

    return result.iloc[0]
