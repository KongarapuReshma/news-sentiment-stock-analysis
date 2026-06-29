"""
News Sentiment & Stock Data Analysis
--------------------------------------
Pulls recent daily stock price data for a given ticker, pulls recent news
headlines about that company, scores each headline's sentiment, and
combines both into a single daily dataset for analysis.

This is a simplified, from-scratch rebuild of an earlier project that
combined structured stock-price data with unstructured news-sentiment data.

Requirements (install first):
    pip install yfinance vaderSentiment pandas requests

Usage:
    python fetch_and_combine.py AAPL
"""

import sys
import pandas as pd
import requests
import yfinance as yf
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# ---------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------
DEFAULT_TICKER = "AAPL"
DAYS_OF_HISTORY = 30

# Free, no-API-key-required news source: Yahoo Finance's RSS-like JSON feed
NEWS_URL_TEMPLATE = (
    "https://query1.finance.yahoo.com/v1/finance/search?q={ticker}"
)


# ---------------------------------------------------------------------
# Step 1: Pull stock price data
# ---------------------------------------------------------------------
def fetch_stock_data(ticker: str, days: int = DAYS_OF_HISTORY) -> pd.DataFrame:
    """Fetch recent daily OHLCV data for a ticker using yfinance."""
    df = yf.download(ticker, period=f"{days}d", interval="1d", progress=False)
    df = df.reset_index()
    df["Date"] = pd.to_datetime(df["Date"]).dt.date
    df = df[["Date", "Open", "High", "Low", "Close", "Volume"]]
    df.columns = ["date", "open", "high", "low", "close", "volume"]
    return df


# ---------------------------------------------------------------------
# Step 2: Pull recent news headlines for the ticker
# ---------------------------------------------------------------------
def fetch_news_headlines(ticker: str) -> pd.DataFrame:
    """Fetch recent news headlines for a ticker from Yahoo Finance search."""
    url = NEWS_URL_TEMPLATE.format(ticker=ticker)
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    data = response.json()

    articles = data.get("news", [])
    rows = []
    for article in articles:
        rows.append(
            {
                "date": pd.to_datetime(
                    article.get("providerPublishTime"), unit="s"
                ).date(),
                "headline": article.get("title", ""),
                "publisher": article.get("publisher", ""),
            }
        )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------
# Step 3: Score sentiment of each headline
# ---------------------------------------------------------------------
def score_sentiment(news_df: pd.DataFrame) -> pd.DataFrame:
    """Add a compound sentiment score (-1 to +1) for each headline using VADER."""
    analyzer = SentimentIntensityAnalyzer()
    news_df = news_df.copy()
    news_df["sentiment_score"] = news_df["headline"].apply(
        lambda text: analyzer.polarity_scores(text)["compound"]
    )
    return news_df


# ---------------------------------------------------------------------
# Step 4: Combine stock data + daily average sentiment
# ---------------------------------------------------------------------
def combine_data(stock_df: pd.DataFrame, news_df: pd.DataFrame) -> pd.DataFrame:
    """Merge daily stock prices with the average news sentiment for that day."""
    daily_sentiment = (
        news_df.groupby("date")["sentiment_score"].mean().reset_index()
    )
    daily_sentiment.columns = ["date", "avg_sentiment"]

    combined = stock_df.merge(daily_sentiment, on="date", how="left")
    combined["avg_sentiment"] = combined["avg_sentiment"].fillna(0)
    combined["daily_return_pct"] = (
        combined["close"].pct_change() * 100
    ).round(2)
    return combined


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------
def main():
    ticker = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_TICKER
    print(f"Fetching data for {ticker}...")

    stock_df = fetch_stock_data(ticker)
    print(f"  Retrieved {len(stock_df)} days of price data.")

    news_df = fetch_news_headlines(ticker)
    print(f"  Retrieved {len(news_df)} news headlines.")

    news_df = score_sentiment(news_df)

    combined_df = combine_data(stock_df, news_df)

    stock_df.to_csv("data/stock_prices.csv", index=False)
    news_df.to_csv("data/news_with_sentiment.csv", index=False)
    combined_df.to_csv("output/combined_daily_data.csv", index=False)

    print("\nSaved:")
    print("  data/stock_prices.csv")
    print("  data/news_with_sentiment.csv")
    print("  output/combined_daily_data.csv")

    print("\nPreview of combined data:")
    print(combined_df.tail(10).to_string(index=False))


if __name__ == "__main__":
    main()
