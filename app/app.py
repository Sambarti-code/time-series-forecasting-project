import sys
import os
import pandas as pd
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.ticker_loader import load_tickers
from src.stock_price import get_stock_price
from src.news_fetch import get_stock_news
from src.forecast import calculate_forecast
from src.sentiment import analyze_sentiment

st.title("Stock Forecasting App")

df = load_tickers()

search_text = st.text_input("Search by company name or ticker")

if search_text:
    filtered_df = df[
        df["Security Name"].str.contains(search_text, case=False, na=False) |
        df["Symbol"].str.contains(search_text, case=False, na=False)
    ]
else:
    filtered_df = df.head(200)

if filtered_df.empty:
    st.warning("No stocks found for your search.")
else:
    selected_symbol = st.selectbox(
        "Select stock",
        filtered_df["Symbol"].tolist(),
        format_func=lambda x: f"{x} - {filtered_df.loc[filtered_df['Symbol'] == x, 'Security Name'].values[0]}"
    )

    if st.button("Submit"):
        st.write("Selected:", selected_symbol)

        stock_df = get_stock_price(selected_symbol)
        news_df = get_stock_news(selected_symbol)
        sentiment_df, sentiment_summary = analyze_sentiment(news_df)

        if stock_df is not None and not stock_df.empty:
            st.write("### Last 2 Years Stock Price")

            if "Close" in stock_df.columns:
                st.line_chart(stock_df["Close"])

            forecast = calculate_forecast(stock_df)

            if forecast:
                sentiment_score = sentiment_summary["average_compound"]
                sentiment_weight = 0.02

                adjusted_average = forecast["predicted_average"] * (1 + sentiment_score * sentiment_weight)
                adjusted_high = forecast["predicted_high"] * (1 + sentiment_score * sentiment_weight)
                adjusted_low = forecast["predicted_low"] * (1 + sentiment_score * sentiment_weight)

                st.write("### Next Day Forecast")
                st.write("Forecast Date:", forecast["forecast_date"])
                st.write("Latest Close:", forecast["latest_close"])
                st.write("7-Day Average:", forecast["moving_average_7"])
                st.write("7-Day Trend:", forecast["trend_7"])

                st.write("Predicted Average:", round(adjusted_average, 2))
                st.write("Predicted High:", round(adjusted_high, 2))
                st.write("Predicted Low:", round(adjusted_low, 2))
                st.write("Sentiment Score Used:", sentiment_score)
        else:
            st.write("No stock price data found.")

        st.write("### Sentiment Summary")

        chart_df = pd.DataFrame(
            {
                "count": [
                    sentiment_summary["positive"],
                    sentiment_summary["negative"],
                    sentiment_summary["neutral"]
                ]
            },
            index=["Positive", "Negative", "Neutral"]
        )

        st.bar_chart(chart_df)
        st.write("Average Sentiment Score:", sentiment_summary["average_compound"])