import yfinance as yf

# Sector indices mapped to Yahoo tickers
SECTOR_INDICES = {
    "NIFTY IT": "^CNXIT",
    "NIFTY BANK": "^NSEBANK",
    "NIFTY PHARMA": "^CNXPHARMA",
    "NIFTY FMCG": "^CNXFMCG",
    "NIFTY AUTO": "^CNXAUTO",
    "NIFTY METAL": "^CNXMETAL",
    "NIFTY ENERGY": "^CNXENERGY"
}

# Fallback stock lists (IMPORTANT because Yahoo doesn't always give constituents)
SECTOR_STOCKS = {
    "NIFTY IT": ["TCS.NS", "INFY.NS", "WIPRO.NS", "HCLTECH.NS"],
    "NIFTY BANK": ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "KOTAKBANK.NS"],
    "NIFTY PHARMA": ["SUNPHARMA.NS", "DRREDDY.NS", "DIVISLAB.NS"],
    "NIFTY AUTO": ["TATAMOTORS.NS", "MARUTI.NS", "EICHERMOT.NS"]
}