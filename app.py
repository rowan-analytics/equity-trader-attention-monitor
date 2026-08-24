import streamlit as st
import pandas as pd
from html import escape


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Equity Trader Attention Monitor",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# COLOUR PALETTE
# Institutional / Janus-inspired
# ============================================================

BACKGROUND = "#09111B"
PANEL = "#101B29"
PANEL_LIGHT = "#142235"
BORDER = "#26384D"

WHITE = "#F4F7FA"
MUTED = "#91A3B7"

TEAL = "#16B8A6"
BLUE = "#4A83F3"

GREEN = "#31C48D"
YELLOW = "#EAB308"
AMBER = "#F59E0B"
RED = "#EF5B5B"


# ============================================================
# GLOBAL CSS
# ============================================================

st.html(
    f"""
    <style>

    /* Main application */
    .stApp {{
        background:
            radial-gradient(
                circle at 90% 0%,
                rgba(22,184,166,0.07),
                transparent 26%
            ),
            linear-gradient(
                180deg,
                {BACKGROUND} 0%,
                #080F18 100%
            );

        color: {WHITE};
    }}

    .block-container {{
        max-width: 1500px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }}

    /* Reduce excessive vertical space */
    div[data-testid="stVerticalBlock"] {{
        gap: 0.65rem;
    }}

    /* Divider */
    hr {{
        border-color: {BORDER} !important;
        margin-top: 1.2rem !important;
        margin-bottom: 1.2rem !important;
    }}

    /* Tabs */
    button[data-baseweb="tab"] {{
        font-weight: 650;
        padding-left: 14px;
        padding-right: 14px;
    }}

    /* Inputs */
    div[data-baseweb="select"] > div {{
        background-color: {PANEL} !important;
        border-color: {BORDER} !important;
    }}

    /* Data tables */
    div[data-testid="stDataFrame"] {{
        border: 1px solid {BORDER};
        border-radius: 9px;
        overflow: hidden;
    }}

    /* Hero */
    .hero {{
        padding: 8px 0 20px 0;
        border-bottom: 1px solid {BORDER};
        margin-bottom: 22px;
    }}

    .hero-kicker {{
        color: {TEAL};
        font-size: 12px;
        font-weight: 750;
        letter-spacing: 2px;
        margin-bottom: 8px;
    }}

    .hero-title {{
        color: {WHITE};
        font-size: 35px;
        font-weight: 720;
        letter-spacing: -1px;
        line-height: 1.1;
    }}

    .hero-subtitle {{
        color: {MUTED};
        font-size: 15px;
        margin-top: 8px;
    }}

    .hero-amp {{
        color: {TEAL};
        font-weight: 800;
        padding: 0 4px;
    }}

    /* Section headings */
    .section-title {{
        color: {WHITE};
        font-size: 20px;
        font-weight: 680;
        margin-top: 8px;
    }}

    .section-description {{
        color: {MUTED};
        font-size: 13px;
        margin-top: 3px;
        margin-bottom: 12px;
    }}

    /* Metric cards */
    .metric-card {{
        background:
            linear-gradient(
                145deg,
                {PANEL_LIGHT},
                {PANEL}
            );

        border: 1px solid {BORDER};
        border-radius: 10px;

        padding: 15px 17px;
        min-height: 104px;

        box-shadow: 0 5px 18px rgba(0,0,0,0.14);
    }}

    .metric-card:hover {{
        border-color: #3A526D;
    }}

    .metric-label {{
        color: {MUTED};
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.8px;
        margin-bottom: 7px;
    }}

    .metric-value {{
        font-size: 27px;
        font-weight: 700;
        line-height: 1.05;
    }}

    .metric-caption {{
        color: {MUTED};
        font-size: 11px;
        margin-top: 8px;
    }}

    /* Selected stock */
    .stock-banner {{
        background:
            linear-gradient(
                90deg,
                rgba(22,184,166,0.09),
                rgba(74,131,243,0.025)
            );

        border: 1px solid {BORDER};
        border-left: 3px solid {TEAL};
        border-radius: 10px;

        padding: 14px 18px;

        display: flex;
        justify-content: space-between;
        align-items: center;

        margin-bottom: 12px;
    }}

    .stock-name {{
        color: {WHITE};
        font-size: 24px;
        font-weight: 700;
    }}

    .stock-ticker {{
        color: {MUTED};
        font-size: 14px;
        margin-left: 8px;
    }}

    .status-pill {{
        border-radius: 40px;
        padding: 7px 14px;
        font-size: 12px;
        font-weight: 750;
        letter-spacing: 0.5px;
    }}

    /* Brief */
    .brief-card {{
        background: {PANEL};
        border: 1px solid {BORDER};
        border-radius: 10px;
        padding: 17px 19px;
        min-height: 160px;
    }}

    .brief-title {{
        font-size: 12px;
        font-weight: 750;
        letter-spacing: 0.9px;
        margin-bottom: 10px;
        text-transform: uppercase;
    }}

    .brief-body {{
        color: #D9E0E9;
        line-height: 1.6;
        font-size: 14px;
    }}

    /* Small RAG legend */
    .legend {{
        color: {MUTED};
        font-size: 12px;
        margin-top: 6px;
        margin-bottom: 3px;
    }}

    .legend-dot {{
        font-size: 14px;
        padding-right: 3px;
    }}

    </style>
    """
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def as_bool(value):

    if isinstance(value, str):

        return value.strip().lower() in [
            "true",
            "1",
            "yes"
        ]

    return bool(value)


def attention_colour(score):

    score = int(score)

    if score >= 4:
        return RED

    if score == 3:
        return AMBER

    if score == 2:
        return YELLOW

    if score == 1:
        return BLUE

    return GREEN


def performance_colour(value):

    if value > 0:
        return GREEN

    if value < 0:
        return RED

    return MUTED


def volume_colour(value):

    if value >= 1.50:
        return RED

    if value >= 1.25:
        return AMBER

    return GREEN


def volatility_colour(value):

    if value >= 1.25:
        return RED

    if value >= 1.10:
        return AMBER

    return GREEN


def zscore_colour(value):

    value = abs(value)

    if value >= 2.0:
        return RED

    if value >= 1.5:
        return AMBER

    return GREEN


def trend_colour(value):

    value = str(value).upper()

    if value == "UP":
        return GREEN

    if value == "DOWN":
        return RED

    return MUTED


# ============================================================
# DATAFRAME STYLE FUNCTIONS
# ============================================================

def style_attention(value):

    colour = attention_colour(value)

    return (
        f"color:{colour};"
        f"font-weight:700;"
    )


def style_return(value):

    colour = performance_colour(value)

    return (
        f"color:{colour};"
        f"font-weight:650;"
    )


def style_volume(value):

    colour = volume_colour(value)

    return (
        f"color:{colour};"
        f"font-weight:650;"
    )


def style_zscore(value):

    colour = zscore_colour(value)

    return (
        f"color:{colour};"
        f"font-weight:650;"
    )


# ============================================================
# HTML COMPONENTS
# ============================================================

def section_header(title, description=""):

    st.html(
        f"""
        <div>
            <div class="section-title">
                {escape(str(title))}
            </div>

            <div class="section-description">
                {escape(str(description))}
            </div>
        </div>
        """
    )


def metric_card(
    label,
    value,
    colour=WHITE,
    caption=""
):

    st.html(
        f"""
        <div class="metric-card">

            <div class="metric-label">
                {escape(str(label))}
            </div>

            <div
                class="metric-value"
                style="color:{colour};"
            >
                {escape(str(value))}
            </div>

            <div class="metric-caption">
                {escape(str(caption))}
            </div>

        </div>
        """
    )


def brief_card(
    title,
    body,
    colour=TEAL
):

    body = (
        escape(str(body))
        .replace("\n", "<br>")
    )

    st.html(
        f"""
        <div
            class="brief-card"
            style="border-top:2px solid {colour};"
        >

            <div
                class="brief-title"
                style="color:{colour};"
            >
                {escape(str(title))}
            </div>

            <div class="brief-body">
                {body}
            </div>

        </div>
        """
    )


# ============================================================
# LOAD DATA
# ============================================================

attention = pd.read_csv(
    "data/trader_attention.csv"
)


required_columns = [

    "Company",
    "Ticker",
    "Price_GBP",

    "Attention_Score",
    "Attention_Level",

    "Return_1D",
    "Return_5D",
    "Return_20D",
    "Return_60D",
    "Return_1Y",

    "Vs_FTSE_1D",
    "Vs_FTSE_5D",
    "Vs_FTSE_20D",
    "Vs_FTSE_60D",
    "Vs_FTSE_1Y",

    "Volatility_20D",
    "Volatility_Ratio",
    "Volume_Ratio",
    "Price_ZScore",
    "Trend",

    "Flag_Volume",
    "Flag_Relative_Move",
    "Flag_Volatility",
    "Flag_Price_Move",

    "Reasons"
]


missing_columns = [
    column
    for column in required_columns
    if column not in attention.columns
]


if missing_columns:

    st.error(
        "Missing required columns: "
        + ", ".join(missing_columns)
    )

    st.stop()


# ============================================================
# HERO
# ============================================================

st.html(
    f"""
    <div class="hero">

        <div class="hero-kicker">
            EMEA EQUITY TRADING PROTOTYPE
        </div>

        <div class="hero-title">
            Equity Trader Attention Monitor
        </div>

        <div class="hero-subtitle">
            Market Data
            <span class="hero-amp">&amp;</span>
            Decision Support
            &nbsp;·&nbsp;
            systematic surveillance for human-led trading decisions
        </div>

    </div>
    """
)


# ============================================================
# DESK ATTENTION
# ============================================================

section_header(
    "Desk Attention",
    "Current equity universe ranked by quantitative attention level."
)


very_high_count = int(
    (
        attention["Attention_Score"] == 4
    ).sum()
)

high_count = int(
    (
        attention["Attention_Score"] == 3
    ).sum()
)

secondary_count = int(
    (
        attention["Attention_Score"] == 2
    ).sum()
)

low_count = int(
    (
        attention["Attention_Score"] <= 1
    ).sum()
)


col1, col2, col3, col4 = st.columns(4)


with col1:

    metric_card(
        "VERY HIGH ATTENTION",
        very_high_count,
        RED,
        "4 / 4 attention triggers"
    )


with col2:

    metric_card(
        "HIGH ATTENTION",
        high_count,
        AMBER,
        "3 / 4 attention triggers"
    )


with col3:

    metric_card(
        "SECONDARY WATCHLIST",
        secondary_count,
        YELLOW,
        "2 / 4 attention triggers"
    )


with col4:

    metric_card(
        "LOW / NORMAL",
        low_count,
        GREEN,
        "0–1 / 4 attention triggers"
    )


st.html(
    f"""
    <div class="legend">
        <span style="color:{RED};">●</span> Very High
        &nbsp;&nbsp;
        <span style="color:{AMBER};">●</span> High
        &nbsp;&nbsp;
        <span style="color:{YELLOW};">●</span> Attention
        &nbsp;&nbsp;
        <span style="color:{GREEN};">●</span> Normal
    </div>
    """
)


# ============================================================
# PRIORITY QUEUE
# ============================================================

st.divider()


section_header(
    "Desk Priority Queue",
    "Names surfaced by the attention engine for further investigation."
)


priority_tab, secondary_tab = st.tabs(
    [
        "High Priority",
        "Secondary Watchlist"
    ]
)


# ============================================================
# HIGH PRIORITY TAB
# ============================================================

with priority_tab:

    high_priority = attention[
        attention["Attention_Score"] >= 3
    ].copy()


    high_priority = high_priority.sort_values(
        [
            "Attention_Score",
            "Vs_FTSE_1D"
        ],
        ascending=[
            False,
            False
        ]
    )


    if high_priority.empty:

        st.success(
            "No equities currently score 3/4 or 4/4."
        )


    else:

        high_display = high_priority[
            [
                "Company",
                "Ticker",
                "Attention_Score",
                "Return_1D",
                "Vs_FTSE_1D",
                "Volume_Ratio",
                "Price_ZScore",
                "Reasons"
            ]
        ].copy()


        styled_high = (

            high_display.style

            .format(
                {
                    "Attention_Score": "{:.0f}/4",
                    "Return_1D": "{:+.2%}",
                    "Vs_FTSE_1D": "{:+.2%}",
                    "Volume_Ratio": "{:.2f}x",
                    "Price_ZScore": "{:+.2f}"
                }
            )

            .map(
                style_attention,
                subset=["Attention_Score"]
            )

            .map(
                style_return,
                subset=[
                    "Return_1D",
                    "Vs_FTSE_1D"
                ]
            )

            .map(
                style_volume,
                subset=["Volume_Ratio"]
            )

            .map(
                style_zscore,
                subset=["Price_ZScore"]
            )
        )


        st.dataframe(
            styled_high,
            hide_index=True,
            use_container_width=True
        )


# ============================================================
# SECONDARY TAB
# ============================================================

with secondary_tab:

    secondary = attention[
        attention["Attention_Score"] == 2
    ].copy()


    secondary = secondary.sort_values(
        "Vs_FTSE_1D",
        ascending=False
    )


    if secondary.empty:

        st.info(
            "No equities currently score 2/4."
        )


    else:

        secondary_display = secondary[
            [
                "Company",
                "Ticker",
                "Attention_Score",
                "Return_1D",
                "Vs_FTSE_1D",
                "Reasons"
            ]
        ].copy()


        styled_secondary = (

            secondary_display.style

            .format(
                {
                    "Attention_Score": "{:.0f}/4",
                    "Return_1D": "{:+.2%}",
                    "Vs_FTSE_1D": "{:+.2%}"
                }
            )

            .map(
                style_attention,
                subset=["Attention_Score"]
            )

            .map(
                style_return,
                subset=[
                    "Return_1D",
                    "Vs_FTSE_1D"
                ]
            )
        )


        st.dataframe(
            styled_secondary,
            hide_index=True,
            use_container_width=True
        )


# ============================================================
# INVESTIGATE EQUITY
# ============================================================

st.divider()


section_header(
    "Investigate Equity",
    "Move from desk-level surveillance into a single-security view."
)


nav1, nav2 = st.columns(
    [
        1,
        2
    ]
)


with nav1:

    view_mode = st.radio(
        "Universe",
        [
            "Priority Names",
            "All Equities"
        ],
        horizontal=True
    )


if view_mode == "Priority Names":

    priority_names = attention[
        attention["Attention_Score"] >= 2
    ].sort_values(
        [
            "Attention_Score",
            "Vs_FTSE_1D"
        ],
        ascending=[
            False,
            False
        ]
    )


    available_stocks = (
        priority_names["Company"]
        .tolist()
    )


    if not available_stocks:

        available_stocks = sorted(
            attention["Company"].unique()
        )


else:

    available_stocks = sorted(
        attention["Company"].unique()
    )


with nav2:

    selected_company = st.selectbox(
        "Selected Equity",
        available_stocks
    )


stock = attention[
    attention["Company"] == selected_company
].iloc[0]


score = int(
    stock["Attention_Score"]
)

status_colour = attention_colour(
    score
)


# ============================================================
# STOCK BANNER
# ============================================================

st.html(
    f"""
    <div class="stock-banner">

        <div>

            <span class="stock-name">
                {escape(str(stock['Company']))}
            </span>

            <span class="stock-ticker">
                {escape(str(stock['Ticker']))}
            </span>

        </div>

        <div
            class="status-pill"
            style="
                color:{status_colour};
                border:1px solid {status_colour};
                background:{status_colour}18;
            "
        >
            {escape(str(stock['Attention_Level']))}
            &nbsp;·&nbsp;
            {score}/4
        </div>

    </div>
    """
)


# ============================================================
# PRIMARY EQUITY SNAPSHOT
# ============================================================

col1, col2, col3, col4 = st.columns(4)


with col1:

    metric_card(
        "PRICE",
        f"£{stock['Price_GBP']:.2f}",
        TEAL,
        "Latest available daily close"
    )


with col2:

    metric_card(
        "1 DAY RETURN",
        f"{stock['Return_1D']:+.2%}",
        performance_colour(
            stock["Return_1D"]
        ),
        "Daily equity performance"
    )


with col3:

    metric_card(
        "VS FTSE",
        f"{stock['Vs_FTSE_1D']:+.2%}",
        performance_colour(
            stock["Vs_FTSE_1D"]
        ),
        "1D benchmark-relative return"
    )


with col4:

    metric_card(
        "ATTENTION",
        f"{score}/4",
        status_colour,
        str(stock["Attention_Level"])
    )


# ============================================================
# MARKET BEHAVIOUR
# ALL ON ONE ROW
# ============================================================

section_header(
    "Market Behaviour",
    "Participation, volatility and statistical context."
)


col1, col2, col3, col4, col5 = st.columns(5)


with col1:

    metric_card(
        "20D REALISED VOL",
        f"{stock['Volatility_20D']:.1%}",
        BLUE,
        "Annualised"
    )


with col2:

    metric_card(
        "VOLATILITY RATIO",
        f"{stock['Volatility_Ratio']:.2f}x",
        volatility_colour(
            stock["Volatility_Ratio"]
        ),
        "20D volatility vs 60D"
    )


with col3:

    metric_card(
        "VOLUME RATIO",
        f"{stock['Volume_Ratio']:.2f}x",
        volume_colour(
            stock["Volume_Ratio"]
        ),
        "Today vs prior 20D average"
    )


with col4:

    metric_card(
        "PRICE Z-SCORE",
        f"{stock['Price_ZScore']:+.2f}",
        zscore_colour(
            stock["Price_ZScore"]
        ),
        "Move vs recent distribution"
    )


with col5:

    metric_card(
        "20 / 50 TREND",
        str(stock["Trend"]),
        trend_colour(
            stock["Trend"]
        ),
        "Directional context"
    )


# ============================================================
# AUTOMATED BRIEF FUNCTION
# ============================================================

def generate_trader_brief(stock):

    score = int(
        stock["Attention_Score"]
    )


    # --------------------------------------------------------
    # WHAT'S HAPPENING
    # --------------------------------------------------------

    if stock["Return_1D"] >= 0:
        direction = "up"
    else:
        direction = "down"


    if stock["Vs_FTSE_1D"] >= 0:
        relative_direction = "outperforming"
    else:
        relative_direction = "underperforming"


    happening = (

        f"{stock['Company']} is {direction} "
        f"{abs(stock['Return_1D']):.2%} today and "
        f"{relative_direction} the FTSE by "
        f"{abs(stock['Vs_FTSE_1D']):.2%}. "

        f"Trading volume is "
        f"{stock['Volume_Ratio']:.2f}x "
        f"its recent average."
    )


    if stock["Volatility_Ratio"] >= 1.25:

        happening += (

            " Recent volatility is elevated "
            "relative to its longer-term baseline."
        )

    else:

        happening += (

            " Recent volatility remains broadly "
            "within its longer-term range."
        )


    # --------------------------------------------------------
    # PERFORMANCE CONTEXT
    # --------------------------------------------------------

    longer_term = [
        stock["Vs_FTSE_20D"],
        stock["Vs_FTSE_60D"],
        stock["Vs_FTSE_1Y"]
    ]


    if (
        stock["Vs_FTSE_1D"] > 0
        and all(
            value < 0
            for value in longer_term
        )
    ):

        performance_context = (

            "Today's relative strength contrasts with "
            "underperformance versus the FTSE over the "
            "20-day, 60-day and one-year periods. "

            "The current session therefore represents "
            "a notable change from the longer-term "
            "relative trend."
        )


    elif (
        stock["Vs_FTSE_1D"] < 0
        and all(
            value > 0
            for value in longer_term
        )
    ):

        performance_context = (

            "Today's relative weakness contrasts with "
            "outperformance versus the FTSE over the "
            "20-day, 60-day and one-year periods. "

            "The session therefore represents a break "
            "from the stronger longer-term relative trend."
        )


    elif stock["Vs_FTSE_1D"] > 0:

        performance_context = (

            f"The stock is outperforming the FTSE today "
            f"by {stock['Vs_FTSE_1D']:+.2%}. "

            f"Relative performance is "
            f"{stock['Vs_FTSE_5D']:+.2%} over 5 days, "
            f"{stock['Vs_FTSE_20D']:+.2%} over 20 days, "
            f"{stock['Vs_FTSE_60D']:+.2%} over 60 days and "
            f"{stock['Vs_FTSE_1Y']:+.2%} over one year. "

            "The longer horizons help distinguish persistent "
            "relative strength from a single-session move."
        )


    else:

        performance_context = (

            f"The stock is underperforming the FTSE today "
            f"by {abs(stock['Vs_FTSE_1D']):.2%}. "

            f"Relative performance is "
            f"{stock['Vs_FTSE_5D']:+.2%} over 5 days, "
            f"{stock['Vs_FTSE_20D']:+.2%} over 20 days, "
            f"{stock['Vs_FTSE_60D']:+.2%} over 60 days and "
            f"{stock['Vs_FTSE_1Y']:+.2%} over one year. "

            "The longer horizons help distinguish temporary "
            "weakness from a broader relative trend."
        )


    # --------------------------------------------------------
    # WHY FLAGGED
    # --------------------------------------------------------

    flags = []


    if as_bool(
        stock["Flag_Volume"]
    ):

        flags.append(
            "✓ Elevated trading volume"
        )

    else:

        flags.append(
            "✗ Normal trading volume"
        )


    if as_bool(
        stock["Flag_Relative_Move"]
    ):

        if stock["Vs_FTSE_1D"] >= 0:

            flags.append(
                "✓ Significant FTSE outperformance"
            )

        else:

            flags.append(
                "✓ Significant FTSE underperformance"
            )

    else:

        flags.append(
            "✗ No significant FTSE-relative move"
        )


    if as_bool(
        stock["Flag_Volatility"]
    ):

        flags.append(
            "✓ Elevated recent volatility"
        )

    else:

        flags.append(
            "✗ Volatility not materially elevated"
        )


    if as_bool(
        stock["Flag_Price_Move"]
    ):

        flags.append(
            "✓ Statistically unusual price move"
        )

    else:

        flags.append(
            "✗ No extreme price anomaly"
        )


    # --------------------------------------------------------
    # WHAT TO WATCH
    # --------------------------------------------------------

    watch = []


    if stock["Vs_FTSE_1D"] > 0:

        watch.append(
            "• Whether FTSE-relative strength persists"
        )

    else:

        watch.append(
            "• Whether FTSE-relative weakness persists"
        )


    if stock["Volume_Ratio"] >= 1.5:

        watch.append(
            "• Whether above-average trading volume continues"
        )

    else:

        watch.append(
            "• Whether trading participation begins to increase"
        )


    if stock["Volatility_Ratio"] >= 1.25:

        watch.append(
            "• Whether elevated volatility begins to normalise"
        )

    else:

        watch.append(
            "• Whether realised volatility begins to increase"
        )


    if abs(
        stock["Price_ZScore"]
    ) >= 2:

        watch.append(
            "• Whether the abnormal move persists or mean-reverts"
        )

    else:

        watch.append(
            "• Whether the move becomes statistically abnormal"
        )


    # --------------------------------------------------------
    # EXECUTION CONTEXT
    # --------------------------------------------------------

    if (
        stock["Volume_Ratio"] >= 1.5
        and
        stock["Volatility_Ratio"] >= 1.25
    ):

        execution = (

            "Above-normal trading activity combined with "
            "elevated volatility suggests the name warrants "
            "closer monitoring from an execution perspective. "

            "The current dataset does not contain bid/ask "
            "spreads, order-book depth or transaction-cost data, "
            "so no conclusion is made about execution quality."
        )


    elif stock["Volatility_Ratio"] >= 1.25:

        execution = (

            "Realised volatility is elevated relative to its "
            "longer-term baseline. This may justify additional "
            "execution attention, although intraday liquidity "
            "and spread data would be needed for a fuller view."
        )


    elif stock["Volume_Ratio"] >= 1.5:

        execution = (

            "Trading participation is above its recent average. "
            "The increase in activity is worth monitoring, "
            "although daily data alone cannot determine spread "
            "conditions, liquidity or market impact."
        )


    else:

        execution = (

            "Current volume and volatility conditions do not "
            "indicate an unusually elevated execution environment "
            "from the available daily market data."
        )


    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    if score == 4:

        status = "VERY HIGH ATTENTION — 4/4"

    elif score == 3:

        status = "HIGH ATTENTION — 3/4"

    elif score == 2:

        status = "ATTENTION — 2/4"

    elif score == 1:

        status = "WATCH — 1/4"

    else:

        status = "NORMAL — 0/4"


    return {

        "happening": happening,
        "performance": performance_context,
        "flags": flags,
        "watch": watch,
        "execution": execution,
        "status": status

    }


# ============================================================
# ANALYSIS TABS
# ============================================================

st.divider()


performance_tab, brief_tab, methodology_tab = st.tabs(
    [
        "Performance",
        "Automated Trader Brief",
        "Methodology"
    ]
)


# ============================================================
# PERFORMANCE TAB
# ============================================================

with performance_tab:

    section_header(
        "Relative Performance",
        "Absolute equity performance and excess return versus the FTSE."
    )


    performance_table = pd.DataFrame(
        {

            "Period": [
                "1 Day",
                "5 Days",
                "20 Days",
                "60 Days",
                "1 Year"
            ],

            "Stock": [
                stock["Return_1D"],
                stock["Return_5D"],
                stock["Return_20D"],
                stock["Return_60D"],
                stock["Return_1Y"]
            ],

            "Vs FTSE": [
                stock["Vs_FTSE_1D"],
                stock["Vs_FTSE_5D"],
                stock["Vs_FTSE_20D"],
                stock["Vs_FTSE_60D"],
                stock["Vs_FTSE_1Y"]
            ]
        }
    )


    performance_style = (

        performance_table.style

        .format(
            {
                "Stock": "{:+.2%}",
                "Vs FTSE": "{:+.2%}"
            }
        )

        .map(
            style_return,
            subset=[
                "Stock",
                "Vs FTSE"
            ]
        )
    )


    st.dataframe(
        performance_style,
        hide_index=True,
        use_container_width=True
    )


# ============================================================
# AUTOMATED TRADER BRIEF TAB
# ============================================================

with brief_tab:

    brief = generate_trader_brief(
        stock
    )


    row1_col1, row1_col2 = st.columns(2)


    with row1_col1:

        brief_card(
            "What's Happening",
            brief["happening"],
            TEAL
        )


    with row1_col2:

        brief_card(
            "Performance Context",
            brief["performance"],
            BLUE
        )


    row2_col1, row2_col2 = st.columns(2)


    with row2_col1:

        brief_card(
            "Why It Was Flagged",
            "\n".join(
                brief["flags"]
            ),
            status_colour
        )


    with row2_col2:

        brief_card(
            "What To Watch",
            "\n".join(
                brief["watch"]
            ),
            AMBER
        )


    brief_card(
        "Execution Context",
        brief["execution"],
        BLUE
    )


    st.html(
        f"""
        <div
            style="
                margin-top:10px;
                padding:13px 17px;
                border-radius:9px;
                border:1px solid {status_colour};
                background:{status_colour}12;
            "
        >

            <span
                style="
                    color:{MUTED};
                    font-size:11px;
                    font-weight:750;
                    letter-spacing:1px;
                "
            >
                DESK STATUS
            </span>

            <span
                style="
                    color:{status_colour};
                    font-size:14px;
                    font-weight:750;
                    margin-left:15px;
                "
            >
                {escape(brief['status'])}
            </span>

        </div>
        """
    )


# ============================================================
# METHODOLOGY TAB
# ============================================================

with methodology_tab:

    section_header(
        "Attention Engine",
        "Transparent prototype thresholds used to prioritise trader attention."
    )


    col1, col2, col3, col4 = st.columns(4)


    with col1:

        metric_card(
            "PRICE ANOMALY",
            "|Z| ≥ 2.0",
            RED,
            "Daily move vs recent distribution"
        )


    with col2:

        metric_card(
            "VOLUME ANOMALY",
            "≥ 1.50x",
            RED,
            "Today vs prior 20D average"
        )


    with col3:

        metric_card(
            "RELATIVE MOVE",
            "≥ ±1.0%",
            RED,
            "Absolute daily move vs FTSE"
        )


    with col4:

        metric_card(
            "VOLATILITY REGIME",
            "≥ 1.25x",
            RED,
            "20D realised volatility vs 60D"
        )


    st.info(
        "Prototype thresholds are intentionally transparent. "
        "In a production trading environment they would be "
        "calibrated using historical distributions, security "
        "characteristics and trader feedback."
    )


    st.caption(
        "RAG colours are visual prioritisation aids only. "
        "They are not buy, sell or execution recommendations. "
        "The prototype uses public daily market data and does "
        "not include bid/ask spreads, order-book depth, market "
        "impact or transaction-cost analysis."
    )



    