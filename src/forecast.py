import pandas as pd

def calculate_forecast(stock_df):
    if stock_df is None or stock_df.empty:
        return None

    df = stock_df.copy()

    # Flatten columns if yfinance returns MultiIndex
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df.columns = [str(col).strip() for col in df.columns]

    # Handle missing Close
    if "Close" not in df.columns:
        if "Adj Close" in df.columns:
            df["Close"] = df["Adj Close"]
        else:
            return None

    # Make sure High and Low exist
    if "High" not in df.columns or "Low" not in df.columns:
        return None

    df = df.dropna(subset=["Close", "High", "Low"])

    if len(df) < 14:
        return None

    # Base = latest closing price
    latest_close = df["Close"].iloc[-1]

    # 7-day rolling average
    ma_7 = df["Close"].tail(7).mean()

    # 7-day trend
    recent_7 = df["Close"].tail(7)
    trend = recent_7.iloc[-1] - recent_7.iloc[0]

    # Forecast average
    predicted_average = (
        latest_close
        + (trend * 0.5)
        + ((ma_7 - latest_close) * 0.3)
    )

    # Recent volatility from 14-day average range
    recent_range = (df["High"].tail(14) - df["Low"].tail(14)).mean()

    predicted_high = predicted_average + (recent_range / 2)
    predicted_low = predicted_average - (recent_range / 2)

    # Next business day
    last_date = df.index[-1]
    if not isinstance(last_date, pd.Timestamp):
        last_date = pd.to_datetime(last_date)
    next_date = last_date + pd.offsets.BDay(1)

    return {
        "forecast_date": next_date.date(),
        "latest_close": round(float(latest_close), 2),
        "moving_average_7": round(float(ma_7), 2),
        "trend_7": round(float(trend), 2),
        "predicted_average": round(float(predicted_average), 2),
        "predicted_high": round(float(predicted_high), 2),
        "predicted_low": round(float(predicted_low), 2),
    }