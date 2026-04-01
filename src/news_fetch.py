import yfinance as yf
import pandas as pd

def get_stock_news(ticker):
    news = yf.Search(ticker, news_count=50).news or []
    rows = []
    for item in news:
        rows.append({
            "published_date": pd.to_datetime(item.get("providerPublishTime"), unit="s", errors="coerce", utc=True).tz_localize(None),
            "title": item.get("title"),
            "publisher": item.get("publisher"),
            "link": item.get("link")
        })
    df = pd.DataFrame(rows).dropna(subset=["published_date"])
    cutoff = pd.Timestamp.utcnow().tz_localize(None) - pd.Timedelta(days=14)
    return df[df["published_date"] >= cutoff].sort_values("published_date", ascending=False)