import pandas as pd
import ta

def add_indicators(df):
    # ✅ Force Close to be 1D Series
    close = df["Close"]

    # If it's accidentally 2D → flatten it
    if isinstance(close, pd.DataFrame):
        close = close.squeeze()

    df["SMA20"] = ta.trend.sma_indicator(close, window=20)
    df["SMA50"] = ta.trend.sma_indicator(close, window=50)
    df["SMA200"] = ta.trend.sma_indicator(close, window=200)

    df["RSI"] = ta.momentum.rsi(close, window=14)

    macd = ta.trend.MACD(close)
    df["MACD"] = macd.macd()
    df["MACD_SIGNAL"] = macd.macd_signal()

    df["Volatility"] = close.pct_change().rolling(20).std()

    return df