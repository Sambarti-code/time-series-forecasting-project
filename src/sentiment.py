import pandas as pd
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

try:
    nltk.data.find("sentiment/vader_lexicon.zip")
except LookupError:
    nltk.download("vader_lexicon")

def analyze_sentiment(news_df):
    if news_df is None or news_df.empty:
        return pd.DataFrame(), {
            "average_compound": 0,
            "positive": 0,
            "negative": 0,
            "neutral": 0
        }

    df = news_df.copy()
    analyzer = SentimentIntensityAnalyzer()
    now = pd.Timestamp.now()

    compound_scores = []
    weights = []
    sentiment_labels = []

    for _, row in df.iterrows():
        text = str(row.get("title", ""))
        score = analyzer.polarity_scores(text)["compound"]

        published_date = row.get("published_date")
        if pd.isna(published_date):
            days_old = 14
        else:
            days_old = (now - published_date).days
            if pd.isna(days_old) or days_old < 0:
                days_old = 0

        weight = 1 / (1 + days_old)

        compound_scores.append(score)
        weights.append(weight)

        if score >= 0.05:
            sentiment_labels.append("Positive")
        elif score <= -0.05:
            sentiment_labels.append("Negative")
        else:
            sentiment_labels.append("Neutral")

    df["compound_score"] = compound_scores
    df["weight"] = weights
    df["sentiment"] = sentiment_labels

    total_weight = df["weight"].sum()
    weighted_score = 0 if total_weight == 0 else (df["compound_score"] * df["weight"]).sum() / total_weight

    summary = {
        "average_compound": round(weighted_score, 3),
        "positive": int((df["sentiment"] == "Positive").sum()),
        "negative": int((df["sentiment"] == "Negative").sum()),
        "neutral": int((df["sentiment"] == "Neutral").sum())
    }

    return df, summary