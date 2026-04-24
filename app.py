import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import ta

# -----------------------------
# CONFIG
# -----------------------------
st.set_page_config(layout="wide")
st.title("📈 Swing Trading Dashboard (India)")

# -----------------------------
# DYNAMIC SECTORS (INDEX-BASED)
# -----------------------------
SECTOR_INDICES = {
    "NIFTY 50": "^NSEI",
    "NIFTY BANK": "^NSEBANK",
    "NIFTY IT": "^CNXIT",
    "NIFTY AUTO": "^CNXAUTO",
    "NIFTY PHARMA": "^CNXPHARMA",
    "NIFTY FMCG": "^CNXFMCG",
    "NIFTY METAL": "^CNXMETAL"
}

# fallback stocks (can expand)
SECTOR_STOCKS = {
    "NIFTY 50": ["RELIANCE.NS", "TCS.NS", "INFY.NS"],
    "NIFTY BANK": ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS"],
    "NIFTY IT": ["TCS.NS", "INFY.NS", "WIPRO.NS"],
    "NIFTY AUTO": ["TATAMOTORS.NS", "MARUTI.NS"],
    "NIFTY PHARMA": ["SUNPHARMA.NS", "DRREDDY.NS"],
}

# -----------------------------
# SIDEBAR
# -----------------------------
st.sidebar.header("Controls")

sector = st.sidebar.selectbox("Select Sector", list(SECTOR_INDICES.keys()))

stocks_list = SECTOR_STOCKS.get(sector, [])

selected_stocks = st.sidebar.multiselect(
    "Select Stocks",
    stocks_list,
    default=stocks_list[:1] if stocks_list else []
)

custom = st.sidebar.text_input("Add Any Stock (e.g. RELIANCE.NS)")

if custom:
    selected_stocks.append(custom.upper())

if not selected_stocks:
    st.warning("Please select at least one stock")
    st.stop()

# -----------------------------
# DATE RANGE
# -----------------------------
end_date = datetime.today()
start_date = end_date - timedelta(days=5 * 365)

# -----------------------------
# HELPERS
# -----------------------------
def clean_columns(df):
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    else:
        df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]
    return df


def get_close(df):
    close = df["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.squeeze()
    return close


def add_indicators(df):
    close = get_close(df)

    df["SMA20"] = ta.trend.sma_indicator(close, window=20)
    df["SMA50"] = ta.trend.sma_indicator(close, window=50)
    df["SMA200"] = ta.trend.sma_indicator(close, window=200)

    df["RSI"] = ta.momentum.rsi(close, window=14)

    macd = ta.trend.MACD(close)
    df["MACD"] = macd.macd()
    df["MACD_SIGNAL"] = macd.macd_signal()

    df["Volatility"] = close.pct_change().rolling(20).std()

    return df


@st.cache_data
def load_data(ticker):
    df = yf.download(ticker, start=start_date, end=end_date)

    if df.empty:
        return df

    df = clean_columns(df)
    return df


# -----------------------------
# MAIN LOGIC
# -----------------------------
summary = []

for stock in selected_stocks:

    st.divider()
    st.header(f"📊 {stock}")

    df = load_data(stock)

    if df.empty or "Close" not in df.columns:
        st.warning(f"No valid data for {stock}")
        continue

    try:
        df = add_indicators(df)
        df = clean_columns(df)
    except Exception as e:
        st.error(f"Indicator error for {stock}: {e}")
        continue

    df = df.dropna()

    if df.empty:
        st.warning(f"Not enough data for indicators: {stock}")
        continue

    latest = df.iloc[-1]

    # -----------------------------
    # PRICE CHART
    # -----------------------------
    fig, ax = plt.subplots()
    ax.plot(df["Close"], label="Close")
    ax.plot(df["SMA20"], label="SMA20")
    ax.plot(df["SMA50"], label="SMA50")
    ax.legend()
    st.pyplot(fig)

    # -----------------------------
    # INDICATORS
    # -----------------------------
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("RSI")
        st.line_chart(df["RSI"])

    with col2:
        st.subheader("MACD")
        if "MACD" in df.columns and "MACD_SIGNAL" in df.columns:
            st.line_chart(df[["MACD", "MACD_SIGNAL"]])
        else:
            st.warning("MACD data missing")

    # -----------------------------
    # METRICS
    # -----------------------------
    c1, c2, c3 = st.columns(3)
    c1.metric("Close", round(latest["Close"], 2))
    c2.metric("RSI", round(latest["RSI"], 2))
    c3.metric("Volatility", round(latest["Volatility"], 4))

    # -----------------------------
    # SIGNALS
    # -----------------------------
    signal = "Neutral"
    if latest["RSI"] < 30:
        signal = "🟢 Oversold"
    elif latest["RSI"] > 70:
        signal = "🔴 Overbought"

    trend = "Uptrend" if latest["SMA20"] > latest["SMA50"] else "Downtrend"

    st.write(f"**Signal:** {signal}")
    st.write(f"**Trend:** {trend}")

    # -----------------------------
    # SCORING
    # -----------------------------
    score = 0
    if latest["RSI"] < 30:
        score += 1
    if latest["SMA20"] > latest["SMA50"]:
        score += 1

    summary.append({
        "Stock": stock,
        "Close": round(latest["Close"], 2),
        "RSI": round(latest["RSI"], 2),
        "Trend": trend,
        "Score": score
    })

# -----------------------------
# SCREENER TABLE
# -----------------------------
if summary:
    st.divider()
    st.header("📋 Stock Screener")

    summary_df = pd.DataFrame(summary)
    summary_df = summary_df.sort_values(by="Score", ascending=False)

    st.dataframe(summary_df, use_container_width=True)