# News Sentiment & Stock Data Analysis

A small ETL project that combines structured stock price data with
unstructured news sentiment data to explore the relationship between
news coverage and daily stock price movement.

## Problem

Stock prices are influenced by many factors, including the tone of news
coverage about a company. This project builds a simple pipeline to test
that relationship directly: pull recent price history, pull recent news
headlines, score the headlines for sentiment, and merge both into a single
daily dataset for analysis.

## Approach

1. **Stock data** — daily OHLCV (Open/High/Low/Close/Volume) price data
   pulled via the `yfinance` library for a given ticker.
2. **News data** — recent news headlines for the same company pulled from
   Yahoo Finance's public search endpoint.
3. **Sentiment scoring** — each headline scored using `vaderSentiment`
   (VADER), producing a compound sentiment score between -1 (negative) and
   +1 (positive).
4. **ETL / combination** — daily average sentiment is merged with that
   day's stock price data into a single combined dataset, along with
   day-over-day percentage return.
5. **Visualization** — closing price plotted against average daily
   sentiment, plus a distribution of daily returns, to visually inspect
   any relationship.

## Tech Stack

- **Python**, **pandas** — data wrangling and ETL
- **yfinance** — stock price data
- **requests** — pulling news headlines
- **vaderSentiment** — sentiment scoring
- **matplotlib** — visualization

## Project Structure

```
news-sentiment-stock-analysis/
├── fetch_and_combine.py   # Pulls stock + news data, scores sentiment, merges
├── visualize.py            # Plots price vs sentiment, return distribution
├── requirements.txt
├── data/                    # Raw fetched data (stock prices, scored news)
└── output/                  # Combined dataset + generated charts
```

## Running locally

```bash
pip install -r requirements.txt
python fetch_and_combine.py AAPL     # fetch & combine data for a ticker
python visualize.py                   # generate charts from the combined data
```

You can pass any valid stock ticker as an argument to `fetch_and_combine.py`
(defaults to AAPL if none is given).

## Notes

This is a simplified, from-scratch rebuild of an earlier academic/personal
project that used Azure SQL for storage and OLAP-style reporting queries.
This version uses local CSV files instead of a cloud database to keep the
project easy to run and review, while keeping the same core pipeline:
fetch → score → merge → visualize.
