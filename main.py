import yfinance as yf
import pandas as pd
import numpy as np
from pathlib import Path


# ============================================================
# EQUITY TRADER ATTENTION MONITOR
# ============================================================


# ============================================================
# 1. EQUITY UNIVERSE
# ============================================================

equities = {
    "SHEL.L": "Shell",
    "BP.L": "BP",
    "AZN.L": "AstraZeneca",
    "GSK.L": "GSK",
    "HSBA.L": "HSBC",
    "BARC.L": "Barclays",
    "LSEG.L": "London Stock Exchange Group",
    "ULVR.L": "Unilever",
    "RR.L": "Rolls-Royce",
    "REL.L": "RELX",
    "ANTO.L": "Antofagasta",
    "JD.L": "JD Sports Fashion",
    "AAL.L": "Anglo American",
    "GLEN.L": "Glencore",
    "FRES.L": "Fresnillo",
    "SN.L": "Smith & Nephew",
    "RKT.L": "Reckitt",
    "III.L": "3i Group",
    "IMI.L": "IMI",
    "STJ.L": "St James's Place",
}

benchmark = "^FTSE"

tickers = list(equities.keys()) + [benchmark]


print("=" * 70)
print("EQUITY TRADER ATTENTION MONITOR")
print("=" * 70)


# ============================================================
# 2. DOWNLOAD MARKET DATA
# ============================================================

print("\nDownloading market data...")


data = yf.download(
    tickers=tickers,
    period="2y",
    interval="1d",
    auto_adjust=True,
    group_by="ticker",
    progress=False,
    threads=False
)


# ============================================================
# IMPORTANT:
# REMOVE CURRENT INCOMPLETE LONDON TRADING SESSION
# ============================================================

# Get today's date in London, regardless of where this computer is.
london_today = pd.Timestamp.now(
    tz="Europe/London"
).date()


# Yahoo can expose today's daily candle while the market is still open.
# We deliberately remove today's row so that:
#
# - volume is a completed daily volume
# - 1D returns are based on completed sessions
# - volatility metrics use completed observations
# - anomaly scores are not distorted by a partial trading day

data = data.loc[
    data.index.date < london_today
]


if data.empty:
    raise ValueError(
        "No completed market data available."
    )


print("Download complete.")

print(
    f"Latest completed session: "
    f"{data.index[-1].date()}"
)


# ============================================================
# 3. DATA VALIDATION
# ============================================================

print("\n" + "=" * 70)
print("DATA VALIDATION")
print("=" * 70)


print(
    f"\nStart: {data.index.min().date()}"
)

print(
    f"End:   {data.index.max().date()}"
)

print(
    f"Trading observations downloaded: {len(data)}"
)


for ticker in tickers:

    try:

        ticker_data = data[ticker]

        missing_close = (
            ticker_data["Close"]
            .isna()
            .sum()
        )

        missing_volume = (
            ticker_data["Volume"]
            .isna()
            .sum()
        )


        if ticker == benchmark:
            name = "FTSE 100"

        else:
            name = equities[ticker]


        print(
            f"{name:<30}"
            f" Close missing: {missing_close:<4}"
            f" Volume missing: {missing_volume:<4}"
        )


    except Exception:

        print(
            f"WARNING: Unable to validate {ticker}"
        )


# ============================================================
# 4. LATEST COMPLETED MARKET DATA
# ============================================================

latest_rows = []


for ticker, company in equities.items():

    ticker_data = (
        data[ticker]
        .dropna(
            subset=["Close"]
        )
    )


    if ticker_data.empty:

        print(
            f"WARNING: No valid data for "
            f"{company} ({ticker})"
        )

        continue


    latest = ticker_data.iloc[-1]


    latest_rows.append(
        {
            "Ticker": ticker,
            "Company": company,
            "Close": latest["Close"],
            "Volume": latest["Volume"]
        }
    )


latest_market = pd.DataFrame(
    latest_rows
)


# ============================================================
# 5. CREATE OUTPUT FOLDER
# ============================================================

Path("data").mkdir(
    exist_ok=True
)


data.to_csv(
    "data/raw_market_data.csv"
)

latest_market.to_csv(
    "data/latest_market_data.csv",
    index=False
)


# ============================================================
# 6. BUILD CLEAN CLOSE TABLE
# ============================================================

print("\n" + "=" * 70)
print("PERFORMANCE ENGINE")
print("=" * 70)


close_prices = pd.DataFrame(
    {
        ticker: data[ticker]["Close"]
        for ticker in tickers
    }
)


# Only use observations where FTSE data exists.
close_prices = close_prices.loc[
    close_prices[benchmark].notna()
]


# Use a common completed trading-date set.
#
# This avoids generating fake zero returns from forward-filled
# prices or comparing securities across different session dates.

analysis_prices = (
    close_prices
    .dropna()
)


if analysis_prices.empty:

    raise ValueError(
        "No common completed observations available."
    )


analysis_date = (
    analysis_prices.index[-1]
    .date()
)


print(
    f"\nAnalysis session: {analysis_date}"
)

print(
    f"Common observations: {len(analysis_prices)}"
)


# ============================================================
# 7. PERFORMANCE ENGINE
# ============================================================

return_periods = {
    "1D": 1,
    "5D": 5,
    "20D": 20,
    "60D": 60,
    "1Y": 252
}


returns = {}


for label, days in return_periods.items():

    returns[label] = (
        analysis_prices
        .pct_change(
            periods=days,
            fill_method=None
        )
    )


# ============================================================
# FTSE PERFORMANCE
# ============================================================

benchmark_returns = {}


for label in return_periods:

    benchmark_returns[label] = (
        returns[label][benchmark]
        .iloc[-1]
    )


print("\nFTSE 100 PERFORMANCE")


for label, value in benchmark_returns.items():

    print(
        f"{label:<5}: {value:+.2%}"
    )


# ============================================================
# BUILD EQUITY PERFORMANCE TABLE
# ============================================================

performance_rows = []


for ticker, company in equities.items():

    latest_close = (
        analysis_prices[ticker]
        .iloc[-1]
    )


    row = {
        "Ticker": ticker,
        "Company": company,

        # Yahoo normally quotes London shares in pence.
        "Price_GBP": latest_close / 100
    }


    for label in return_periods:

        stock_return = (
            returns[label][ticker]
            .iloc[-1]
        )

        ftse_return = (
            benchmark_returns[label]
        )

        relative_return = (
            stock_return
            - ftse_return
        )


        row[
            f"Return_{label}"
        ] = stock_return


        row[
            f"Vs_FTSE_{label}"
        ] = relative_return


    performance_rows.append(
        row
    )


performance = pd.DataFrame(
    performance_rows
)


performance.to_csv(
    "data/equity_performance.csv",
    index=False
)


# ============================================================
# 8. DAILY RETURNS
# ============================================================

daily_returns = (
    analysis_prices
    .pct_change(
        fill_method=None
    )
)


# ============================================================
# 9. REALISED VOLATILITY
# ============================================================

# Recent 20-day volatility.
volatility_20d = (
    daily_returns
    .rolling(20)
    .std()
    * np.sqrt(252)
)


# Longer 60-day volatility baseline.
volatility_60d = (
    daily_returns
    .rolling(60)
    .std()
    * np.sqrt(252)
)


# Detect a change in volatility rather than simply
# identifying securities that are naturally volatile.
volatility_ratio = (
    volatility_20d
    / volatility_60d
)


# ============================================================
# 10. VOLUME ANALYSIS
# ============================================================

volume_data = pd.DataFrame(
    {
        ticker: data[ticker]["Volume"]
        for ticker in equities
    }
)


volume_data = (
    volume_data
    .reindex(
        analysis_prices.index
    )
)


# Compare today's COMPLETED volume with the previous
# 20 completed sessions.

average_volume_20d = (
    volume_data
    .shift(1)
    .rolling(20)
    .mean()
)


volume_ratio = (
    volume_data
    / average_volume_20d
)


# ============================================================
# 11. PRICE Z-SCORE
# ============================================================

# Compare today's return with the PRIOR 20-session
# return distribution.

prior_return_mean = (
    daily_returns
    .shift(1)
    .rolling(20)
    .mean()
)


prior_return_std = (
    daily_returns
    .shift(1)
    .rolling(20)
    .std()
)


price_zscore = (
    (
        daily_returns
        - prior_return_mean
    )
    / prior_return_std
)


# ============================================================
# 12. TREND
# ============================================================

ma20 = (
    analysis_prices
    .rolling(20)
    .mean()
)


ma50 = (
    analysis_prices
    .rolling(50)
    .mean()
)


# ============================================================
# 13. MARKET BEHAVIOUR TABLE
# ============================================================

behaviour_rows = []


for ticker, company in equities.items():

    vol_20 = (
        volatility_20d[ticker]
        .iloc[-1]
    )

    vol_60 = (
        volatility_60d[ticker]
        .iloc[-1]
    )

    vol_ratio = (
        volatility_ratio[ticker]
        .iloc[-1]
    )

    volume_multiple = (
        volume_ratio[ticker]
        .iloc[-1]
    )

    zscore = (
        price_zscore[ticker]
        .iloc[-1]
    )

    current_ma20 = (
        ma20[ticker]
        .iloc[-1]
    )

    current_ma50 = (
        ma50[ticker]
        .iloc[-1]
    )


    if current_ma20 > current_ma50:

        trend = "UP"

    else:

        trend = "DOWN"


    behaviour_rows.append(
        {
            "Ticker": ticker,
            "Company": company,

            "Volatility_20D": vol_20,
            "Volatility_60D": vol_60,

            "Volatility_Ratio": vol_ratio,

            "Volume_Ratio": volume_multiple,

            "Price_ZScore": zscore,

            "MA20": current_ma20,
            "MA50": current_ma50,

            "Trend": trend
        }
    )


behaviour = pd.DataFrame(
    behaviour_rows
)


behaviour.to_csv(
    "data/market_behaviour.csv",
    index=False
)


# ============================================================
# 14. TRADER ATTENTION ENGINE
# ============================================================

print("\n" + "=" * 70)
print("TRADER ATTENTION ENGINE")
print("=" * 70)


attention = performance.merge(
    behaviour,
    on=[
        "Ticker",
        "Company"
    ],
    how="inner"
)


# ============================================================
# 15. ATTENTION CONDITIONS
# ============================================================

# 1. Statistically unusual daily price move.
attention[
    "Flag_Price_Move"
] = (
    attention[
        "Price_ZScore"
    ].abs()
    >= 2.0
)


# 2. Elevated completed-session volume.
attention[
    "Flag_Volume"
] = (
    attention[
        "Volume_Ratio"
    ]
    >= 1.50
)


# 3. Significant movement relative to FTSE.
attention[
    "Flag_Relative_Move"
] = (
    attention[
        "Vs_FTSE_1D"
    ].abs()
    >= 0.01
)


# 4. Recent volatility regime materially above baseline.
attention[
    "Flag_Volatility"
] = (
    attention[
        "Volatility_Ratio"
    ]
    >= 1.25
)


# ============================================================
# 16. ATTENTION SCORE
# ============================================================

attention[
    "Attention_Score"
] = (

    attention[
        "Flag_Price_Move"
    ].astype(int)

    +

    attention[
        "Flag_Volume"
    ].astype(int)

    +

    attention[
        "Flag_Relative_Move"
    ].astype(int)

    +

    attention[
        "Flag_Volatility"
    ].astype(int)

)


# ============================================================
# 17. HUMAN-READABLE REASONS
# ============================================================

def build_reasons(row):

    reasons = []


    if row["Flag_Price_Move"]:

        if row["Price_ZScore"] > 0:

            reasons.append(
                "Unusual upside price move"
            )

        else:

            reasons.append(
                "Unusual downside price move"
            )


    if row["Flag_Volume"]:

        reasons.append(
            "Elevated trading volume"
        )


    if row["Flag_Relative_Move"]:

        if row["Vs_FTSE_1D"] > 0:

            reasons.append(
                "Significant FTSE outperformance"
            )

        else:

            reasons.append(
                "Significant FTSE underperformance"
            )


    if row["Flag_Volatility"]:

        reasons.append(
            "Elevated recent volatility"
        )


    if not reasons:

        reasons.append(
            "No major anomalies"
        )


    return "; ".join(
        reasons
    )


attention[
    "Reasons"
] = attention.apply(
    build_reasons,
    axis=1
)


# ============================================================
# 18. ATTENTION LEVELS
# ============================================================

def attention_level(score):

    if score == 4:
        return "VERY HIGH"

    elif score == 3:
        return "HIGH"

    elif score == 2:
        return "ATTENTION"

    elif score == 1:
        return "WATCH"

    else:
        return "NORMAL"


attention[
    "Attention_Level"
] = (
    attention[
        "Attention_Score"
    ]
    .apply(
        attention_level
    )
)


# ============================================================
# 19. RANK EQUITIES
# ============================================================

attention[
    "_Abs_ZScore"
] = (
    attention[
        "Price_ZScore"
    ].abs()
)


attention = (
    attention
    .sort_values(
        by=[
            "Attention_Score",
            "_Abs_ZScore"
        ],
        ascending=[
            False,
            False
        ]
    )
    .drop(
        columns=[
            "_Abs_ZScore"
        ]
    )
)


# ============================================================
# 20. DISPLAY ATTENTION RESULTS
# ============================================================

flagged = attention[
    attention[
        "Attention_Score"
    ]
    >= 2
]


print(
    f"\nCompleted analysis session: "
    f"{analysis_date}"
)


print(
    "\nNAMES REQUIRING ATTENTION\n"
)


if flagged.empty:

    print(
        "No equities currently meet "
        "the attention threshold."
    )


else:

    for _, row in flagged.iterrows():

        print("-" * 70)

        print(
            f"{row['Company']} "
            f"({row['Ticker']})"
        )

        print(
            f"Attention: "
            f"{int(row['Attention_Score'])}/4 "
            f"[{row['Attention_Level']}]"
        )

        print(
            f"1D Return: "
            f"{row['Return_1D']:+.2%}"
        )

        print(
            f"Vs FTSE: "
            f"{row['Vs_FTSE_1D']:+.2%}"
        )

        print(
            f"Volume Ratio: "
            f"{row['Volume_Ratio']:.2f}x"
        )

        print(
            f"Price Z-Score: "
            f"{row['Price_ZScore']:+.2f}"
        )

        print(
            f"Volatility Ratio: "
            f"{row['Volatility_Ratio']:.2f}x"
        )

        print(
            f"Trend: "
            f"{row['Trend']}"
        )

        print(
            f"Reasons: "
            f"{row['Reasons']}"
        )


# ============================================================
# 21. SAVE FINAL ATTENTION DATA
# ============================================================

attention.to_csv(
    "data/trader_attention.csv",
    index=False
)


print("\n" + "=" * 70)
print("FILES SAVED")
print("=" * 70)


print(
    "data/raw_market_data.csv"
)

print(
    "data/latest_market_data.csv"
)

print(
    "data/equity_performance.csv"
)

print(
    "data/market_behaviour.csv"
)

print(
    "data/trader_attention.csv"
)


print("\nAnalysis complete.")