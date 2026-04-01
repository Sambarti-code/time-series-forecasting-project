import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from src.ticker_loader import load_tickers
from src.stock_price import get_stock_price
from src.news_fetch import get_stock_news

st.title("Stock Forecasting App")
df=load_tickers(); s=st.text_input("Search by company name or ticker")
f=df[df["Security Name"].str.contains(s,case=False,na=False)|df["Symbol"].str.contains(s,case=False,na=False)] if s else df.head(200)
selected_symbol=st.selectbox("Select stock", f["Symbol"].tolist(), format_func=lambda x: f"{x} - {f.loc[f['Symbol']==x,'Security Name'].values[0]}")
if st.button("Submit"):
    st.write("Selected:", selected_symbol)
    stock_df = get_stock_price(selected_symbol)
    news_df = get_stock_news(selected_symbol)
    st.dataframe(stock_df.tail(20))
    st.dataframe(news_df)