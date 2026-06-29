"""
Visualize Stock Price vs News Sentiment
-----------------------------------------
Reads the combined daily dataset produced by fetch_and_combine.py and
plots closing price alongside average daily news sentiment, so trends
between the two can be visually compared.

Usage:
    python visualize.py
"""

import pandas as pd
import matplotlib.pyplot as plt

COMBINED_DATA_PATH = "output/combined_daily_data.csv"


def load_combined_data(path: str = COMBINED_DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    return df


def plot_price_and_sentiment(df: pd.DataFrame):
    fig, ax1 = plt.subplots(figsize=(10, 5))

    ax1.plot(df["date"], df["close"], color="tab:blue", label="Closing Price")
    ax1.set_xlabel("Date")
    ax1.set_ylabel("Closing Price ($)", color="tab:blue")
    ax1.tick_params(axis="y", labelcolor="tab:blue")

    ax2 = ax1.twinx()
    ax2.plot(
        df["date"],
        df["avg_sentiment"],
        color="tab:orange",
        label="Avg News Sentiment",
        linestyle="--",
    )
    ax2.set_ylabel("Avg News Sentiment (-1 to 1)", color="tab:orange")
    ax2.tick_params(axis="y", labelcolor="tab:orange")

    fig.suptitle("Stock Closing Price vs. Daily News Sentiment")
    fig.tight_layout()
    plt.savefig("output/price_vs_sentiment.png")
    print("Saved chart to output/price_vs_sentiment.png")
    plt.show()


def plot_daily_return_distribution(df: pd.DataFrame):
    plt.figure(figsize=(8, 5))
    plt.hist(df["daily_return_pct"].dropna(), bins=15, color="tab:green")
    plt.title("Distribution of Daily Returns (%)")
    plt.xlabel("Daily Return (%)")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig("output/daily_return_distribution.png")
    print("Saved chart to output/daily_return_distribution.png")
    plt.show()


def main():
    df = load_combined_data()
    plot_price_and_sentiment(df)
    plot_daily_return_distribution(df)


if __name__ == "__main__":
    main()
